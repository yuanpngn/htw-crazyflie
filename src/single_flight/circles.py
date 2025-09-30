# take_off_highlevel_sigproof.py
import time, logging, inspect, math
import cflib.crtp
from cflib.crazyflie import Crazyflie
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie

URI = 'radio://0/80/2M'  # <- your working URI from CFClient

# --- Tunables ---------------------------------------------------------------
HOVER_HEIGHT = 0.4        # meters
ASCENT_VEL   = 0.5        # m/s
DESCENT_VEL  = 0.20       # m/s  (gentler landing)
LOITER_BEFORE_CIRCLES = 3.0  # seconds to pause after takeoff before circles
CIRCLE_RADIUS_INCH = 3.0
CIRCLE_RADIUS_M    = CIRCLE_RADIUS_INCH * 0.0254  # ≈0.0762 m
SECONDS_PER_CIRCLE = 5.0
CIRCLE_POINTS      = 28   # more points = smoother circle
LOITER_AFTER_CIRCLES = 2.0  # optional pause before landing
# ---------------------------------------------------------------------------

logging.basicConfig(level=logging.INFO)

def reset_estimator(cf):
    cf.param.set_value('kalman.resetEstimation','1'); time.sleep(0.1)
    cf.param.set_value('kalman.resetEstimation','0'); time.sleep(1.0)

def call_with_keywords(func, kwargs_ordered):
    """
    Try calling func with keyword names in kwargs_ordered (a list of (name, value)),
    filtered to names that actually exist in the function's signature.
    """
    sig = inspect.signature(func)
    names = [p for p in sig.parameters.keys()]  # bound method: no 'self'
    call_kwargs = {k:v for (k,v) in kwargs_ordered if k in names}
    missing = [n for n,p in sig.parameters.items()
               if p.default is inspect._empty and n not in call_kwargs]
    if missing:
        raise TypeError(f"{func.__name__} requires {missing} (signature: {names})")
    return func(**call_kwargs)

def hl_takeoff_compat(hl, height_m, ascent_vel):
    sig = inspect.signature(hl.takeoff)
    print(f"[dbg] takeoff signature: {list(sig.parameters.keys())}")
    try:
        return call_with_keywords(hl.takeoff, [
            ('height', height_m),
            ('velocity', ascent_vel),
            ('duration_s', max(1.0, height_m / max(0.1, ascent_vel))),
        ])
    except TypeError as e:
        print(f"[dbg] takeoff kw attempt failed: {e}. Trying positional fallbacks...")
        try:
            return hl.takeoff(height_m, ascent_vel)
        except Exception:
            try:
                return hl.takeoff(height_m, max(1.0, height_m / max(0.1, ascent_vel)))
            except Exception:
                return hl.takeoff(height_m)

def hl_land_compat(hl, from_height_m, descent_vel):
    sig = inspect.signature(hl.land)
    print(f"[dbg] land signature: {list(sig.parameters.keys())}")
    duration = max(1.5, from_height_m / max(0.1, descent_vel))
    try:
        return call_with_keywords(hl.land, [
            ('velocity', descent_vel),
            ('height', 0.0),
            ('duration_s', duration),
        ])
    except TypeError as e:
        print(f"[dbg] land kw attempt failed: {e}. Trying positional fallbacks...")
        for attempt in [
            lambda: hl.land(descent_vel, duration),
            lambda: hl.land(0.0,       duration),
            lambda: hl.land(duration),
        ]:
            try:
                return attempt()
            except Exception as ee:
                last = ee
        raise RuntimeError(f"Could not call hl.land compatibly: {last}")

def hl_go_to_compat(hl, x, y, z, yaw=0.0, duration_s=1.0, relative=True):
    """
    Compatibility wrapper for various go_to signatures:
    tries keyword combos, then a few positional fallbacks.
    """
    try:
        return call_with_keywords(hl.go_to, [
            ('x', x), ('y', y), ('z', z),
            ('yaw', yaw),
            ('duration_s', max(0.1, duration_s)),
            ('relative', relative),
        ])
    except TypeError as e:
        print(f"[dbg] go_to kw attempt failed: {e}. Trying positional fallbacks...")
        # Try common positional orders:
        for attempt in [
            lambda: hl.go_to(x, y, z, yaw, duration_s, relative),
            lambda: hl.go_to(x, y, z, duration_s, relative),
            lambda: hl.go_to(x, y, z, duration_s),
            lambda: hl.go_to(x, y, z),
        ]:
            try:
                return attempt()
            except Exception as ee:
                last = ee
        raise RuntimeError(f"Could not call hl.go_to compatibly: {last}")

def fly_circles(hl, radius_m, z_hold_m, seconds_per_circle=5.0, n_points=28, clockwise=True):
    """
    Draws one circle using small relative go_to steps around the current position.
    Uses HL relative moves so you don't need absolute coordinates.
    """
    if n_points < 8: n_points = 8  # keep it reasonably smooth
    dt = max(0.05, seconds_per_circle / n_points)
    # Direction
    sign = -1.0 if clockwise else 1.0
    # We approximate the circle by stepping along the arc with small chords
    for i in range(n_points):
        theta1 = (2*math.pi) * (i     / n_points)
        theta2 = (2*math.pi) * ((i+1) / n_points)
        # chord from point1 to point2
        x1, y1 = radius_m * math.cos(sign*theta1), radius_m * math.sin(sign*theta1)
        x2, y2 = radius_m * math.cos(sign*theta2), radius_m * math.sin(sign*theta2)
        dx, dy = (x2 - x1), (y2 - y1)
        # Relative nudge at constant altitude
        hl_go_to_compat(hl, dx, dy, 0.0, yaw=0.0, duration_s=dt, relative=True)
        time.sleep(dt)

def main():
    cflib.crtp.init_drivers()

    with SyncCrazyflie(URI, cf=Crazyflie(rw_cache='./cache')) as scf:
        cf = scf.cf
        # Ensure high-level commander is enabled
        cf.param.set_value('commander.enHighLevel', '1')
        # Ensure per-motor override is off if you used it earlier
        try: cf.param.set_value('motorPowerSet.enable', '0')
        except Exception: pass

        reset_estimator(cf)

        # Brushless: ARM before flight
        cf.platform.send_arming_request(True)
        print("Armed.")

        hl = cf.high_level_commander
        try:
            # --- Takeoff & initial loiter -----------------------------------
            hl_takeoff_compat(hl, HOVER_HEIGHT, ASCENT_VEL)
            time.sleep(max(1.0, HOVER_HEIGHT / max(0.1, ASCENT_VEL)) + LOITER_BEFORE_CIRCLES)

            # --- Two small circles at hover altitude ------------------------
            print(f"Flying circle 1 at r≈{CIRCLE_RADIUS_M:.3f} m for {SECONDS_PER_CIRCLE}s")
            fly_circles(hl, CIRCLE_RADIUS_M, HOVER_HEIGHT, SECONDS_PER_CIRCLE, CIRCLE_POINTS, clockwise=True)

            print(f"Flying circle 2 at r≈{CIRCLE_RADIUS_M:.3f} m for {SECONDS_PER_CIRCLE}s")
            fly_circles(hl, CIRCLE_RADIUS_M, HOVER_HEIGHT, SECONDS_PER_CIRCLE, CIRCLE_POINTS, clockwise=False)

            # Optional brief loiter to settle before landing
            time.sleep(LOITER_AFTER_CIRCLES)

            # --- Gentle land -------------------------------------------------
            hl_land_compat(hl, from_height_m=HOVER_HEIGHT, descent_vel=DESCENT_VEL)
            time.sleep(max(2.0, HOVER_HEIGHT / max(0.1, DESCENT_VEL)) + 1.0)
            hl.stop()
            print("Landed.")

        finally:
            try: cf.commander.send_stop_setpoint()
            except Exception: pass
            cf.platform.send_arming_request(False)
            print("Flight complete. Disarmed.")

if __name__ == '__main__':
    main()
