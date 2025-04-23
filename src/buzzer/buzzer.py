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
Demonstration of the buzzer deck
"""

import time
import logging

import cflib.crtp
from cflib.crazyflie import Crazyflie
from cflib.utils import uri_helper
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie

# setting the radio link for communication with the quadcopter
URI = uri_helper.uri_from_env(default='radio://0/80/2M/E7E7E7E7E3')

# setting the logging mode, for displaying console printouts of the set importance
# the "DEBUG"-Mode gives way more Information if needed
logging.basicConfig(level=logging.INFO)

def play_tone_sequence(crazyflie):
    tones = [
        (440, 500),  # A4 (440 Hz) for 500 ms
        (494, 500),  # B4 (494 Hz) for 500 ms
        (523, 500),  # C5 (523 Hz) for 500 ms
    ]

    for frequency, duration in tones:
        crazyflie.param.set_value("sound.freq", frequency)
        
        # activate beeping mode with set frequency
        crazyflie.param.set_value("sound.effect", 12)
        
        # play the sound effekt for this time
        time.sleep(duration / 1000.0)
        
    # disable sound
    crazyflie.param.set_value("sound.effect", 0)

if __name__ == '__main__':
    cflib.crtp.init_drivers()
    with SyncCrazyflie(URI, cf=Crazyflie(rw_cache='./cache')) as scf:
        play_tone_sequence(scf.cf)
        time.sleep(1)
