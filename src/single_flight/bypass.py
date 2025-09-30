# # take_off.py — absolute-height using measured floor (z0)
# import time, logging
# import cflib.crtp
# from cflib.crazyflie import Crazyflie
# from cflib.crazyflie.syncCrazyflie import SyncCrazyflie
# from cflib.crazyflie.log import LogConfig

# URI = 'radio://0/80/2M'

# # ---- Tunables (meters/seconds) --------------------------------------------
# REL_HOVER_M     = 0.5     # hover 0.5 m above the floor
# REL_TOP_M       = 1.0     # climb to 1.5 m above the floor
# TAKEOFF_TIME_S  = 3.0     # time to reach hover
# STEP_UP_TIME_S  = 4.0     # time to climb to top
# HOVER_TIME_S    = 2.0     # time at hover before climbing
# LAND_TIME_S     = 3.0     # landing duration
# WAIT_AFTER_RESET = 3.5    # Kalman/Lighthouse settle time
# # ---------------------------------------------------------------------------

# logging.basicConfig(level=logging.INFO)

# def preset(cf, name, value):
#     try: cf.param.set_value(name, str(value))
#     except Exception as e: print(f"[set] {name} -> {value} failed: {e}")

# def pget(cf, name, default=None):
#     try: return cf.param.get_value(name)
#     except: return default

# def reset_kalman(cf):
#     preset(cf, 'kalman.resetEstimation', 1); time.sleep(0.1)
#     preset(cf, 'kalman.resetEstimation', 0)

# def get_current_z(cf, samples=12, period_ms=50):
#     """Average a few z samples from stateEstimate.z (absolute Z)."""
#     lg = LogConfig(name='pose', period_in_ms=period_ms)
#     lg.add_variable('stateEstimate.z', 'float')
#     vals = []

#     def _cb(ts, data, _):
#         vals.append(float(data['stateEstimate.z']))

#     def _err_cb(_, msg):
#         print("[log] error:", msg)

#     cf.log.add_config(lg)
#     lg.data_received_cb.add_callback(_cb)
#     lg.error_cb.add_callback(_err_cb)
#     lg.start()
#     time.sleep(samples * (period_ms/1000.0) + 0.1)
#     lg.stop()
#     return sum(vals)/len(vals) if vals else 0.0

# def main():
#     cflib.crtp.init_drivers()

#     with SyncCrazyflie(URI, cf=Crazyflie(rw_cache='./cache')) as scf:
#         cf = scf.cf

#         # Ensure HL position stack is on
#         preset(cf, 'commander.enHighLevel', 1)
#         preset(cf, 'stabilizer.estimator', 2)   # Kalman
#         preset(cf, 'stabilizer.controller', 2)  # Position/Mellinger
#         try: preset(cf, 'motorPowerSet.enable', 0)
#         except: pass

#         print("[chk] HL =", pget(cf,'commander.enHighLevel'),
#               " estimator =", pget(cf,'stabilizer.estimator'),
#               " controller =", pget(cf,'stabilizer.controller'),
#               " deck.bcLighthouse =", pget(cf,'deck.bcLighthouse'),
#               " activeBS =", pget(cf,'lighthouse.activeBasestations'),
#               " vbat =", pget(cf,'pm.vbat'))

#         # Reset & settle
#         reset_kalman(cf)
#         print(f"[chk] Kalman reset. Waiting {WAIT_AFTER_RESET:.1f}s…")
#         time.sleep(WAIT_AFTER_RESET)

#         # Measure floor absolute Z (place CF on the floor, still)
#         z0 = get_current_z(cf)
#         print(f"[info] Measured floor Z (z0): {z0:.3f} m")

#         # Compute absolute targets
#         abs_hover = z0 + REL_HOVER_M
#         abs_top   = z0 + REL_TOP_M
#         print(f"[info] abs_hover={abs_hover:.3f} m, abs_top={abs_top:.3f} m")

#         # Arm brushless
#         cf.platform.send_arming_request(True)
#         print("[chk] Armed. Takeoff to hover…")

#         hl = cf.high_level_commander

#         # Takeoff to abs_hover
#         try:
#             hl.takeoff(absolute_height_m=abs_hover, duration_s=TAKEOFF_TIME_S)
#         except TypeError:
#             hl.takeoff(abs_hover, TAKEOFF_TIME_S)
#         time.sleep(TAKEOFF_TIME_S + HOVER_TIME_S)

#         # Climb to abs_top (absolute move)
#         print("[chk] Climbing to top…")
#         try:
#             hl.go_to(x=0.0, y=0.0, z=abs_top, yaw=0.0, duration_s=STEP_UP_TIME_S, relative=False)
#         except TypeError:
#             # Fallback: some stacks accept takeoff() as absolute reposition
#             try:
#                 hl.takeoff(absolute_height_m=abs_top, duration_s=STEP_UP_TIME_S)
#             except TypeError:
#                 hl.takeoff(abs_top, STEP_UP_TIME_S)
#         time.sleep(STEP_UP_TIME_S + 0.5)

#         # Gentle land back to floor (use z0; 0.0 also OK if z0≈0)
#         print("[chk] Landing…")
#         try:
#             hl.land(absolute_height_m=z0, duration_s=LAND_TIME_S)
#         except TypeError:
#             # If keywords unsupported, most stacks accept 0.0 as "land to floor"
#             hl.land(0.0, LAND_TIME_S)
#         time.sleep(LAND_TIME_S + 1.0)

#         hl.stop()
#         try: cf.commander.send_stop_setpoint()
#         except: pass
#         cf.platform.send_arming_request(False)
#         print("[chk] Disarmed. Done.")

# if __name__ == "__main__":
#     main()
import time, logging
import cflib.crtp
from cflib.crazyflie import Crazyflie
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie
from cflib.crazyflie.log import LogConfig

URI = 'radio://0/80/2M'

# ---- Tunables (meters/seconds) --------------------------------------------
REL_HOVER_M = 0.5     # hover 0.5 m above floor
REL_TOP_M   = 0.9     # then 0.9 m above floor
TAKEOFF_T   = 3.0
STEP_T      = 4.0
HOVER_T     = 2.0
LAND_T      = 3.0
SETTLE_T    = 3.5

# Flip/sag guards
MAX_ABS_TILT_DEG = 25.0    # abort if |roll| or |pitch| exceeds this
MIN_VBAT_HOVER   = 3.5     # abort if vbat drops below this while airborne
GUARD_PERIOD_MS  = 50
# ---------------------------------------------------------------------------

logging.basicConfig(level=logging.INFO)

def get_param_blocking(cf, name, timeout=5.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            v = cf.param.get_value(name)
            if v is not None:
                return v
        except Exception:
            pass
        time.sleep(0.1)
    return None

def set_and_confirm(cf, name, value, timeout=3.0):
    try:
        cf.param.set_value(name, str(value))
    except Exception as e:
        print(f"[set-fail] {name} -> {value}: {e}")
        return False
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            if cf.param.get_value(name) == str(value):
                return True
        except Exception:
            pass
        time.sleep(0.05)
    return False

def preset_position_stack(cf):
    # Ensure param TOC is ready
    if get_param_blocking(cf, 'commander.enHighLevel', timeout=5.0) is None:
        raise RuntimeError("Param TOC not ready — aborting")
    ok_hl  = set_and_confirm(cf, 'commander.enHighLevel', 1)
    ok_est = set_and_confirm(cf, 'stabilizer.estimator', 2)   # Kalman
    ok_ctl = set_and_confirm(cf, 'stabilizer.controller', 2)  # Position/Mellinger
    try: set_and_confirm(cf, 'motorPowerSet.enable', 0)
    except: pass

    print("[chk] HL =", cf.param.get_value('commander.enHighLevel'),
          " est =", cf.param.get_value('stabilizer.estimator'),
          " ctrl =", cf.param.get_value('stabilizer.controller'))

    if not (ok_hl and ok_est and ok_ctl):
        raise RuntimeError("Could not set HL/estimator/controller (need 1/2/2).")

def reset_kalman(cf):
    set_and_confirm(cf, 'kalman.resetEstimation', 1)
    time.sleep(0.1)
    set_and_confirm(cf, 'kalman.resetEstimation', 0)

def get_z_and_bs(cf, samples=12, period_ms=50):
    lg = LogConfig(name='pose', period_in_ms=period_ms)
    lg.add_variable('stateEstimate.z', 'float')
    has_bs = True
    try:
        lg.add_variable('lighthouse.activeBasestations', 'uint8_t')
    except Exception:
        has_bs = False

    vals, bs_vals = [], []
    def _cb(ts, data, _):
        if 'stateEstimate.z' in data:
            vals.append(float(data['stateEstimate.z']))
        if has_bs and 'lighthouse.activeBasestations' in data:
            bs_vals.append(int(data['lighthouse.activeBasestations']))

    cf.log.add_config(lg)
    lg.data_received_cb.add_callback(_cb)
    lg.start()
    time.sleep(samples * (period_ms / 1000.0) + 0.2)
    lg.stop()

    z = (sum(vals)/len(vals)) if vals else 0.0
    bs = int(round(sum(bs_vals)/len(bs_vals))) if bs_vals else 0
    return z, bs, has_bs

def start_guard_logger(cf):
    lg = LogConfig(name='guard', period_in_ms=GUARD_PERIOD_MS)
    lg.add_variable('stabilizer.roll', 'float')
    lg.add_variable('stabilizer.pitch', 'float')
    try:
        lg.add_variable('pm.vbat', 'float')
    except Exception:
        pass
    data = {'roll':0.0, 'pitch':0.0, 'vbat':4.2}
    def _cb(ts, d, _):
        if 'stabilizer.roll' in d:  data['roll']  = float(d['stabilizer.roll'])
        if 'stabilizer.pitch' in d: data['pitch'] = float(d['stabilizer.pitch'])
        if 'pm.vbat' in d:          data['vbat']  = float(d['pm.vbat'])
    cf.log.add_config(lg)
    lg.data_received_cb.add_callback(_cb)
    lg.start()
    return lg, data

def guard_ok(att):
    if abs(att['roll']) > MAX_ABS_TILT_DEG or abs(att['pitch']) > MAX_ABS_TILT_DEG:
        print(f"[abort] Excess tilt r={att['roll']:.1f} p={att['pitch']:.1f}")
        return False
    if att.get('vbat', 4.2) < MIN_VBAT_HOVER:
        print(f"[abort] Low vbat {att['vbat']:.2f} V")
        return False
    return True

def main():
    cflib.crtp.init_drivers()
    with SyncCrazyflie(URI, cf=Crazyflie(rw_cache='./cache')) as scf:
        cf = scf.cf

        # 1) Enable HL + position controller (block until ready)
        preset_position_stack(cf)

        # 2) Reset Kalman and let it settle
        reset_kalman(cf)
        print(f"[chk] Kalman reset. Waiting {SETTLE_T:.1f}s…")
        time.sleep(SETTLE_T)

        # 3) Read floor Z and active basestations from LOG
        z0, bs, has_bs = get_z_and_bs(cf)
        print(f"[info] floor z0={z0:.3f} m, activeBS≈{bs}, has_lh_vars={has_bs}")
        if not has_bs:
            raise RuntimeError("Lighthouse log vars missing — flash firmware with Lighthouse support or reseat deck.")
        if bs < 2:
            raise RuntimeError("Need 2 active Lighthouse basestations before HL flight.")

        abs_hover = z0 + REL_HOVER_M
        abs_top   = z0 + REL_TOP_M
        print(f"[info] abs_hover={abs_hover:.3f}, abs_top={abs_top:.3f}")

        # 4) Arm + start safety logger
        cf.platform.send_arming_request(True)
        print("[chk] Armed.")
        guard_lg, att = start_guard_logger(cf)

        hl = cf.high_level_commander
        try:
            # Takeoff to hover
            try:
                hl.takeoff(absolute_height_m=abs_hover, duration_s=TAKEOFF_T)
            except TypeError:
                hl.takeoff(abs_hover, TAKEOFF_T)

            t0 = time.time()
            while time.time() - t0 < TAKEOFF_T + HOVER_T:
                if not guard_ok(att):
                    try: hl.land(absolute_height_m=z0, duration_s=2.0)
                    except TypeError: hl.land(0.0, 2.0)
                    time.sleep(2.5)
                    return
                time.sleep(0.05)

            # Climb to top (absolute move)
            print("[chk] Climb to top…")
            try:
                hl.go_to(x=0.0, y=0.0, z=abs_top, yaw=0.0, duration_s=STEP_T, relative=False)
            except TypeError:
                try: hl.takeoff(absolute_height_m=abs_top, duration_s=STEP_T)
                except TypeError: hl.takeoff(abs_top, STEP_T)

            t1 = time.time()
            while time.time() - t1 < STEP_T + 0.5:
                if not guard_ok(att):
                    try: hl.land(absolute_height_m=z0, duration_s=2.0)
                    except TypeError: hl.land(0.0, 2.0)
                    time.sleep(2.5)
                    return
                time.sleep(0.05)

            # Land
            print("[chk] Landing…")
            try:
                hl.land(absolute_height_m=z0, duration_s=LAND_T)
            except TypeError:
                hl.land(0.0, LAND_T)
            time.sleep(LAND_T + 1.0)

        finally:
            try: guard_lg.stop()
            except: pass
            hl.stop()
            try: cf.commander.send_stop_setpoint()
            except: pass
            cf.platform.send_arming_request(False)
            print("[chk] Disarmed. Done.")

if __name__ == "__main__":
    main()
