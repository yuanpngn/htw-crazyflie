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
Flies a cubic pattern with activated lights as a lightpainting 
via swarm manager and high_level_commander - prepared for use with 2 quadcopters 
Meant to be used with lighthouse-deck and led-ring-deck
"""

import logging
import time
import cflib.crtp
from cflib.crazyflie.swarm import CachedCfFactory
from cflib.crazyflie.swarm import Swarm
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie

# set base height for flight
flight_height = 1.0 #m


def light_check(scf):
    scf.cf.param.set_value('led.bitmask', 255)
    time.sleep(2)
    scf.cf.param.set_value('led.bitmask', 0)
    time.sleep(2)

def take_off(scf):
    commander = scf.cf.high_level_commander
    commander.takeoff(flight_height, 2.0)
    time.sleep(3)

def land(scf):
    commander = scf.cf.high_level_commander
    commander.land(0.0, 2.0)
    time.sleep(2)
    commander.stop()



# starting positions

#     <------ 1 m ----->
#     cf0                   ^
#             ^             :
#             :X            :
#             :             1
#       < ----+             m
#         Y                 :
#                           :
#                    cf2    ⌄


# addresses of the used quadcopters
# -> to be passed with "[]" to be reachable
uris = [
    'radio://0/80/2M/E7E7E7E7E1',   #cf0
    'radio://0/80/2M/E7E7E7E7E3'    #cf2
]

# enable logging outputs to terminal
logging.basicConfig(level=logging.INFO)


# ------------ Initialization Positions -------------------
#        x  -  y  -  z  - time
init_pos = [
    [(  0.2,   0.0,  0.0,  3.0)],
    [( -0.2,  -0.4,  0.0,  3.0)]
]

# dictionary: drone to sequence
init_args = {
    uris[0]: [init_pos[0]],
    uris[1]: [init_pos[1]]
}

def init_pos(scf: SyncCrazyflie, sequence):
    cf = scf.cf
    
    for arguments in sequence:
        commander = scf.cf.high_level_commander

        # reassign variables
        x, y, z  = arguments[0], arguments[1], flight_height + arguments[2]
        duration = arguments[3]

        # print to console
        print('Setting position {} to cf {}'.format((x, y, z), cf.link_uri))
        
        # run flight sequence
        #commander.go_to(x, y, z, 0, duration, relative=True)
        commander.go_to(x, y, z, 0, duration, relative=False)
        
        time.sleep(duration)




# ------------ Big Parallel Square & Light -------------------
box_size     = 0.4  #m
box_duration = 1.0  #s

#go_to(       x,          y,           z, (yaw, duration_s, relative=False, linear=False,)
cf0_coords = [
    # space out horizontally                      time,  LED-MODE
    (       0.0,        0.0, -box_size/2, box_duration,     0),
    # fly square
    (       0.0,  -box_size,         0.0, box_duration,     2),
    ( -box_size,        0.0,         0.0, box_duration,     2),
    (       0.0,   box_size,         0.0, box_duration,     2),
    (  box_size,        0.0,         0.0, box_duration,     2),
    # remove-horizontal space out
    (       0.0,        0.0,  box_size/2, box_duration,     2),
    # time after finished & reset lights
    (       0.0,        0.0,         0.0,          2.0,     0)
]

cf2_coords = [
    # space out horizontally
    (       0.0,        0.0,  box_size/2, box_duration,     0),
    # fly square
    (       0.0,   box_size,         0.0, box_duration,     2),
    (  box_size,        0.0,         0.0, box_duration,     2),
    (       0.0,  -box_size,         0.0, box_duration,     2),
    ( -box_size,        0.0,         0.0, box_duration,     2),
    # remove-horizontal space out 
    (       0.0,        0.0, -box_size/2, box_duration,     2),
    # time after finished & reset lights
    (       0.0,        0.0,         0.0,          2.0,     0)
]

# dictionary: drone to sequence
square_args = {
    uris[0]: [cf0_coords],
    uris[1]: [cf2_coords]
}


def lightpainting_square(scf: SyncCrazyflie, sequence):
    cf = scf.cf
    
    for arguments in sequence:
        commander = scf.cf.high_level_commander

        # reassign variables
        x, y, z  = arguments[0], arguments[1], arguments[2]
        duration = arguments[3]
        light_effect_mode = arguments[4]

        # print to console
        print('Setting position {} to cf {}'.format((x, y, z), cf.link_uri))
        
        # change light mode
        cf.param.set_value("ring.effect", light_effect_mode)
        
        # run flight sequence
        #commander.go_to(x, y, z, 0, duration, relative=True)
        commander.go_to(x, y, z, 0, duration, relative=True)
        time.sleep(duration)




if __name__ == '__main__':
    cflib.crtp.init_drivers()
    factory = CachedCfFactory(rw_cache='./cache')
    
    # swarm 
    with Swarm(uris, factory=factory) as swarm:
        
        
        # when an exception is thrown, all cf's land safely
        try:
                
            # ------ swarm commands with: --------
            # parallel   = for all at the same time ("_safe" means one exeption in one thread results in exeption in every thread)
            # sequential = for every one individually
            # ------------------------------------
            
            print('Connected to  Crazyflies')
            
            # activate and deactivate drone status led's
            swarm.parallel_safe(light_check)
            # wait for stable positions of the drones
            swarm.reset_estimators()
            
            # start and hover
            print('Start')
            swarm.parallel_safe(take_off)
            
            # control individual drones
            print('Position Initialize Drones')
            swarm.parallel_safe(init_pos, args_dict=init_args)

            # lightpainting
            print('Lightpainting Square')
            swarm.parallel_safe(lightpainting_square, args_dict=square_args)
            
            # land and stop
            print('Landing')
            swarm.parallel_safe(land)

        
        except Exception as e:
            print(e)
            land(swarm)