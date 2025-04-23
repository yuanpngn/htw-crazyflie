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
Communication with an individual qudcopter while using the swarm api by using link uri
"""

import logging
import time
import cflib.crtp
from cflib.crazyflie.swarm import CachedCfFactory
from cflib.crazyflie.swarm import Swarm

# setting the radio link for communication with the quadcopter
uris = {
    #'radio://0/80/2M/E7E7E7E7E1',
    #'radio://0/80/2M/E7E7E7E7E2',
    #'radio://0/80/2M/E7E7E7E7E3',
    'radio://0/80/2M/E7E7E7E7E4'
}

# setting the logging mode, for displaying console printouts of the set importance
logging.basicConfig(level=logging.DEBUG)


def light_check(scf):
    scf.cf.param.set_value('led.bitmask', 255)
    time.sleep(2)
    scf.cf.param.set_value('led.bitmask', 0)
    time.sleep(2)

def take_off(scf):
    commander= scf.cf.high_level_commander

    commander.takeoff(1.0, 2.0)
    time.sleep(3)

def land(scf):
    commander= scf.cf.high_level_commander

    commander.land(0.0, 2.0)
    time.sleep(2)
    commander.stop()

def hover_sequence(scf):
    take_off(scf)
    time.sleep(6)
    land(scf)

def get_uri(scf):
    """ 
    Get the uri of the current crazyflie in the individual thread, running this peace of code
    useful for differenciating one quadcopter from the others for exemple to run a seperate peace of code
    """
    
    commander= scf.cf.high_level_commander
    
    # get the current radio-connection 
    uri = scf.cf.link_uri
    print("CURRENT URI: " + uri)
    #... to be continued with your code 


if __name__ == '__main__':
    cflib.crtp.init_drivers()
    factory = CachedCfFactory(rw_cache='./cache')

    with Swarm(uris, factory=factory) as swarm:
        swarm.parallel_safe(light_check)
        swarm.reset_estimators()

        #swarm.parallel_safe(hover_sequence)
        swarm.parallel_safe(get_uri)
