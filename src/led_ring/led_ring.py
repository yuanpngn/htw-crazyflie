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
Demonstration of the led-ring-deck
"""

import time
import logging

import cflib.crtp
from cflib.crazyflie import Crazyflie
from cflib.utils import uri_helper
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie


# define URI of the quadcopter to use
URI = uri_helper.uri_from_env(default='radio://0/80/2M/E7E7E7E7E3')

# enable Logs to be printed out to terminal
# only logs of priority INFO getting printed
logging.basicConfig(level=logging.INFO)


def led_ring_sequence(crazyflie):
    """ cycling through different modes of the led-ring-deck """
    
    print(f"\n--- Effects Demo")
        
    # LED-Ring modes: 
    #   (mode, intensity, duration/s )
    modes = [
        (   0,         0,         1),  # disable led ring deck
        (   2,       255,         3),  # solid circle with full intensity
        (   5,       128,         3),  # beacon mode with mid intensity
        (   7,       200,         3),  # spin mode with high intensity
        (   0,         0,         1)   # disable led ring deck
    ]
    
    for mode, intensity, duration in modes:
        print(f"Setze LED-Ring: Modus {mode}, Helligkeit {intensity}, Dauer {duration}s")
       
        crazyflie.param.set_value("ring.effect", mode)
        
        time.sleep(duration)
         

def led_solid_light_change(crazyflie):
    """ setting individual rgb-values for the led-ring-deck  """
    
    print(f"\n--- Solid Light")
    
    # set light effect to solid color
    crazyflie.param.set_value("ring.effect", 7)
    
    # LED-Ring-Modes: (Red, Green, Blue)
    rgb = [
        ( 20, 20, 20),  # Weiß
        (  0,  0, 20),  # Blue
        (  0, 20,  0),  # Green
        ( 20,  0,  0),  # Red
        (  0,  0,  0),  # Off
        ( 10, 10,  0),  # Yellow Mixed
        ( 15,  7,  5)   # Pink Mixed
    ]
    
    for red, green, blue in rgb:
        print(f"Setze LED-Ring: Red {red}, Green {green}, Blue {blue}")
        
        crazyflie.param.set_value("ring.solidRed", red)
        crazyflie.param.set_value("ring.solidGreen", green)
        crazyflie.param.set_value("ring.solidBlue", blue)
        
        time.sleep(2)


def fade_demo(crazyflie):
    """ using the fade mode and parameter for the led-ring-deck """
    
    print(f"\n --- Fading Light")
    
    # change LED-Ring mode to "Fading Light"
    scf.cf.param.set_value('ring.effect', 14)
    
    # set change time to 1.0 seconds
    scf.cf.param.set_value('ring.fadeTime', 1.0)
    
    # for i in range(0,10000,100):
    #     scf.cf.param.set_value('ring.fadeColor', i)
    #     print(f"Changing color, currently: {i}")
    #     time.sleep(1)
    
    scf.cf.param.set_value('ring.fadeColor', 1000) # blue
    time.sleep(5)
    scf.cf.param.set_value('ring.fadeColor', 100000) # cyan
    time.sleep(5)
    scf.cf.param.set_value('ring.fadeColor', 100000000) # yellow
    time.sleep(5)


def off():
    """ disabling the led-ring-deck """
    
    print(f"\n --- Disabling Light")
    
    scf.cf.param.set_value('ring.effect', 0)



if __name__ == '__main__':
    cflib.crtp.init_drivers()

    with SyncCrazyflie(URI, cf=Crazyflie(rw_cache='./cache')) as scf:
        led_ring_sequence(scf.cf)
        led_solid_light_change(scf.cf)
        fade_demo(scf.cf)
        off(scf.cf)
