# take_off_highlevel_sigproof.py
import time, logging, inspect
import cflib.crtp
from cflib.crazyflie import Crazyflie
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie

URI = 'radio://0/80/2M'  # <- your working URI from CFClient
HOVER_HEIGHT = 0.5
ASCENT_VEL   = 0.5
DESCENT_VEL  = 0.5
HOVER_TIME   = 3.0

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
    # If function still expects more required params, raise meaningful error
    missing = [n for n,p in sig.parameters.items()
               if p.default is inspect._empty and n not in call_kwargs]
    if missing:
        raise TypeError(f"{func.__name__} requires {missing} (signature: {names})")
    return func(**call_kwargs)

def hl_takeoff_compat(hl, height_m, ascent_vel):
    sig = inspect.signature(hl.takeoff)
    print(f"[dbg] takeoff signature: {list(sig.parameters.keys())}")
    # Try common variants using keyword names:
    # (height, velocity) or (height, duration_s) or single (height) etc.
    try:
        # Prefer velocity-based if present
        return call_with_keywords(hl.takeoff, [
            ('height', height_m),
            ('velocity', ascent_vel),
            ('duration_s', max(1.0, height_m / max(0.1, ascent_vel))),
        ])
    except TypeError as e:
        print(f"[dbg] takeoff kw attempt failed: {e}. Trying positional fallbacks...")
        # Fallback attempts in order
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
    # Try keyword-based variants first:
    # (velocity, duration_s) OR (height, duration_s) OR (duration_s) etc.
    try:
        return call_with_keywords(hl.land, [
            ('velocity', descent_vel),
            ('height', 0.0),
            ('duration_s', duration),
        ])
    except TypeError as e:
        print(f"[dbg] land kw attempt failed: {e}. Trying positional fallbacks...")
        # Positional fallbacks in likely orders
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
            # Takeoff
            hl_takeoff_compat(hl, HOVER_HEIGHT, ASCENT_VEL)
            time.sleep(HOVER_TIME + max(1.0, HOVER_HEIGHT / max(0.1, ASCENT_VEL)))

            # Land
            hl_land_compat(hl, from_height_m=HOVER_HEIGHT, descent_vel=DESCENT_VEL)
            # Give some slack to descend, then stop the HL program
            time.sleep(2.0)
            hl.stop()
            print("Landed.")

        finally:
            try: cf.commander.send_stop_setpoint()
            except Exception: pass
            cf.platform.send_arming_request(False)
            print("Flight complete. Disarmed.")

if __name__ == '__main__':
    main()
