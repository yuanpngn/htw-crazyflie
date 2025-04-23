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
Demonstrates flying a circle with a single quadcopter
using the MotionCommander
"""

import logging
import time

import cflib.crtp
from cflib.crazyflie import Crazyflie
from cflib.crazyflie.log import LogConfig
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie
from cflib.positioning.motion_commander import MotionCommander
from cflib.utils import uri_helper

# setting the radio link for communication with the quadcopter
URI = uri_helper.uri_from_env(default='radio://0/80/2M/E7E7E7E7E3')

# setting the logging mode, for displaying console printouts of the set importance
# The "DEBUG"-Mode gives way more Information if needed
logging.basicConfig(level=logging.INFO)


def fly_circle(mc, scale, velocity):
    rate = 360.0 / 5

    #mc.forward(velocity)
    #mc.up(0.5*scale)
    mc.circle_right(0.5*scale, velocity, 360)
    #mc.back(0.5*scale)
    #mc.down(0.5*scale)



if __name__ == '__main__':
    cflib.crtp.init_drivers()
    with SyncCrazyflie(URI, cf=Crazyflie(rw_cache='./cache')) as scf:
        
        # takeoff via calling motion_commander
        with MotionCommander(scf, default_height=0.5) as mc:
            # wait for takeoff to be completed and standing in air, before continuing
            time.sleep(4)
            
            fly_circle(mc, scale=0.4, velocity=0.2)
            
            mc.land()
            # waiting for it to land
            time.sleep(2)
            # closing the motion_commander
            mc.stop()