#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# htw-crazyflie
#
# HTW Dresden Semester Project 2024/2025
# Faculty of Electrical Engineering
#
# Development: Konrad Postel & Jonas Schwarzenberger
# Supervision: Prof. Dr.-Ing T. Zaiczek & Dipl.-Ing. (FH) M. Eckart

"""
Safely land all drones after a connection loss or script crash
"""

import logging
import time
import cflib.crtp
from cflib.crazyflie.log import LogConfig
from cflib.crazyflie.swarm import CachedCfFactory
from cflib.crazyflie.swarm import Swarm
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie

# addresses of all the used drones
# -> to be passed with "[]" to be reachable
uris = [
    'radio://0/80/2M/E7E7E7E7E1',
    'radio://0/80/2M/E7E7E7E7E2',
    'radio://0/80/2M/E7E7E7E7E3',
    'radio://0/80/2M/E7E7E7E7E4'
]

# enable logging
logging.basicConfig(level=logging.INFO)


def land(scf):
    commander = scf.cf.high_level_commander
    commander.land(0.0, 2.0)
    time.sleep(2)
    commander.stop()


if __name__ == '__main__':
    cflib.crtp.init_drivers()
    factory = CachedCfFactory(rw_cache='./cache')
    
    # swarm 
    with Swarm(uris, factory=factory) as swarm:
        
        # ------ swarm commands with: --------
        # parallel = for all at the same time ("_safe" means one exeption in one thread results in exeption in every thread)
        # sequential = for every one individually
        # ------------------------------------
        
        print('Connected to  Crazyflies')
        
        # land and stop
        print('Landing')
        swarm.parallel_safe(land)
