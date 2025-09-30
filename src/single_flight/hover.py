# mc_hover_05m_autotakeoff.py
import time, math, logging
import cflib.crtp
from cflib.crazyflie import Crazyflie
from cflib.crazyflie.log import LogConfig
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie
from cflib.positioning.motion_commander import MotionCommander

URI = 'radio://0/80/2M'
H      = 0.5
HOVERS = 2.5

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def setp(cf, k, v):
    try: cf.param.set_value(k, str(v))
    except Exception as e: logging.warning(f"Set {k}={v} failed: {e}")

def wait_pose(scf, timeout=6.0):
    cf = scf.cf
    lc = LogConfig('pose', 50)
    try: lc.add_variable('stateEstimate.z','float')
    except KeyError: return False
    ok=False; last=float('nan')
    def cb(ts,d,lg):
        nonlocal ok,last
        last = float(d.get('stateEstimate.z', float('nan')))
        ok = math.isfinite(last) and -0.1 <= last <= 3.0
    added = cf.log.add_config(lc)
    if added is False: return False
    lc.data_received_cb.add_callback(cb); lc.start()
    t0=time.time()
    try:
        while time.time()-t0 < timeout:
            if ok:
                logging.info(f"Pose OK (z={last:.3f})"); return True
            time.sleep(0.05)
    finally:
        lc.stop()
    logging.warning(f"Pose not fully settled (last z={last}).")
    return False

def main():
    cflib.crtp.init_drivers()
    with SyncCrazyflie(URI, cf=Crazyflie(rw_cache='./cache')) as scf:
        cf = scf.cf

        # MotionCommander requires HL OFF; use PID for setpoints
        setp(cf, 'commander.enHighLevel', '0')
        setp(cf, 'stabilizer.controller', '1')

        # Fresh estimator + quick settle
        setp(cf, 'kalman.resetEstimation','1'); time.sleep(0.1)
        setp(cf, 'kalman.resetEstimation','0')
        wait_pose(scf, 6.0)

        # 👉 No mc.take_off() call here—default_height triggers auto takeoff
        with MotionCommander(scf, default_height=H) as mc:
            logging.info("Auto takeoff via MotionCommander(default_height=%.2f)", H)
            time.sleep(0.5)         # small settle buffer

            logging.info("Hovering for %.1f s", HOVERS)
            time.sleep(HOVERS)

            logging.info("Landing…")
            mc.land()               # explicit gentle land (also lands on context exit)

        logging.info("MC flight complete.")

if __name__ == "__main__":
    main()
