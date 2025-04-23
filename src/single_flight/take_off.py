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
Just takes off the quadcopter and lands it after a short amount of time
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
URI = uri_helper.uri_from_env(default='radio://0/80/2M/E7E7E7E7E1')

# setting the logging mode, for displaying console printouts of the set importance
# The "DEBUG"-Mode gives way more Information if needed
logging.basicConfig(level=logging.INFO)

def take_off_simple(scf):
    # takeoff via calling motion_commander
    with MotionCommander(scf, default_height=0.3) as mc:
        # wait for takeoff to be completed and standing in air, before continuing
        time.sleep(8)
        # landing 
        mc.land()
        # waiting for it to land
        time.sleep(2)
        # closing the motion_commander
        mc.stop()

if __name__ == '__main__':
    cflib.crtp.init_drivers()

    with SyncCrazyflie(URI, cf=Crazyflie(rw_cache='./cache')) as scf:
        take_off_simple(scf)

