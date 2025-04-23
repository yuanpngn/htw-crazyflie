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
Disable swarms lights of the led-ring-deck to save power or set specific light mode
"""

import logging
import cflib.crtp
from cflib.crazyflie.swarm import CachedCfFactory
from cflib.crazyflie.swarm import Swarm
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie

# addresses of the used quadcopters
# -> to be passed with "[]" to be reachable
uris = [
    'radio://0/80/2M/E7E7E7E7E1',
    'radio://0/80/2M/E7E7E7E7E2',
    'radio://0/80/2M/E7E7E7E7E3',
    'radio://0/80/2M/E7E7E7E7E4'
]

# setting the logging mode, for displaying console printouts of the set importance
# The "DEBUG"-Mode gives way more Information if needed
logging.basicConfig(level=logging.INFO)

# declare light modes to be used individually in this dictionary
light_modes = {
    uris[0]: [0],
    uris[1]: [0],
    uris[2]: [0],
    uris[3]: [0]
}

def set_lights(scf: SyncCrazyflie, sequence):
    cf = scf.cf
    
    # extract light-mode per crazyflie
    light_effect_mode = sequence
    
    # reset light mode
    cf.param.set_value("ring.effect", light_effect_mode)


def disable_lights(scf: SyncCrazyflie):
    cf = scf.cf
    
    # reset light mode
    cf.param.set_value("ring.effect", 0)
    
    

if __name__ == '__main__':
    cflib.crtp.init_drivers()
    factory = CachedCfFactory(rw_cache='./cache')
    
    # swarm 
    with Swarm(uris, factory=factory) as swarm:

        print('Connected to  Crazyflies')
        
        #print('Setting Lights')
        #swarm.sequential(set_lights, light_modes)
        
        print('Disabeling Lights')
        swarm.sequential(disable_lights)
