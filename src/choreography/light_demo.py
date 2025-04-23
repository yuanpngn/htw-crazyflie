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
This short demo displays the capability of effects on the led ring
"""

import time
from cflib.crazyflie.swarm import Swarm
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie

hold_time = 5
available_effects = 4

# set Lighting
def led_ring_run_trough(scf: SyncCrazyflie):
    for i in range (available_effects):
        scf.cf.param.set_value('ring.effect', i)
        time.sleep(hold_time)
    scf.cf.param.set_value('ring.effect', 0)
    scf.cf.param.set_value('ring.headlightEnable', 0)

# run the demo
def run(swarm: Swarm, uris_param):
    global uris
    uris = uris_param
    
    swarm.parallel_safe(led_ring_run_trough)
    