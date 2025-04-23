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
Big demonstration choreography to show the capability of the swarm software

Starting positions of the crazyflies in the room:

            cf1            cf2    
                    ^             
                    :X            
                    :             
              < ----+             
                Y             
                              
            cf3            cf4
            
"""

import logging
import time
import cflib.crtp
from cflib.crazyflie.log import LogConfig
from cflib.crazyflie.swarm import CachedCfFactory
from cflib.crazyflie.swarm import Swarm

# Add external scripts to run
import first_part
import second_part

# Not used currently
# import light_demo

logging.basicConfig(level=logging.INFO)

# Used quadcopters and their addresses
uris = [
    'radio://0/80/2M/E7E7E7E7E1',
    'radio://0/80/2M/E7E7E7E7E2',
    'radio://0/80/2M/E7E7E7E7E3',
    'radio://0/80/2M/E7E7E7E7E4'
]

if __name__ == '__main__':
    cflib.crtp.init_drivers()
    factory = CachedCfFactory(rw_cache='./cache')
    
    with Swarm(uris, factory=factory) as swarm:

        # when an exception is thrown, all cf's land safely
        try:
            first_part.light_check(swarm)

            # currently unused
            #print("Light demo")
            #light_demo.run()

            swarm.reset_estimators()
    
            first_part.takeoff(swarm)
            
            first_part.run(swarm, uris)

            time.sleep(3)

            second_part.run(swarm, uris)
            
            second_part.land_in_formation(swarm)
            
        except Exception as e:
            print(e)
            first_part.land(swarm)
        