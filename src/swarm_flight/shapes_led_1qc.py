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
Flying different shapes via swarm manager and high_level_commander
- prepared for use with 1 quadcopter 
Meant to be used with lighthouse-deck and led-ring-deck
"""

import logging
import time
import cflib.crtp
from cflib.crazyflie.swarm import CachedCfFactory
from cflib.crazyflie.swarm import Swarm
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie

# ----------------- global variables ---------------
# set base height for flight
flight_height = 1.0 #m

# setting the radio link for communication with the quadcopter
# -> to be passed with "[]" to be reachable
uris = [
    'radio://0/80/2M/E7E7E7E7E1'#,   #cf0
    #'radio://0/80/2M/E7E7E7E7E3'    #cf1
]

# setting the logging mode, for displaying console printouts of the set importance
# The "DEBUG"-Mode gives way more Information if needed
logging.basicConfig(level=logging.INFO)


# ------------------ basic functions ----------------------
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
    
    
# ------------------ flight pattern functions ----------------------

#     <------ 1 m ----->
#     cf0            cf1    ^
#             ^             :
#             :X            :
#             :             1
#       < ----+             m
#         Y                 :
#                           :
#     cf3            cf2    ⌄


#        x   -   y   -   z   -  time
init_pos = [
    [(  0.2,    0.0,    0.0,    3.0)],
    [( -0.2,   -0.4,    0.0,    3.0)]
]

# dictionary: add sequence to drone
init_args = {
    uris[0]: [init_pos[0]]
}

def init_pos(scf: SyncCrazyflie, sequence):
    """ function for flying the crazyflies to the individual starting coordinates """
    
    cf = scf.cf
    
    for arguments in sequence:
        commander = scf.cf.high_level_commander

        # reassign variables
        x, y, z  = arguments[0], arguments[1], flight_height + arguments[2]
        duration = arguments[3]

        # print to console
        print('Setting position {} to cf {}'.format((x, y, z), cf.link_uri))
        
        # run flight sequence
        commander.go_to(x, y, z, 0, duration, relative=False)
        # block untill go_to is done
        time.sleep(duration)



def square_sequence(scf):
    """ function and parameters or flying a small square - same commands for all crazyflies and relative coordinate system """
    
    cf = scf.cf
    commander= scf.cf.high_level_commander
    
    box_size = 0.3  #m
    flight_time = 2 #sec
    
    # activate light mode 2
    cf.param.set_value("ring.effect", 2)

    # go_to(x, y, z, yaw, duration_s, relative=False, linear=False, group_mask=ALL_GROUPS
    commander.go_to(box_size, 0, 0, 0, flight_time, relative=True)
    time.sleep(flight_time)

    commander.go_to(0, box_size, 0, 0, flight_time, relative=True)
    time.sleep(flight_time)

    commander.go_to(-box_size, 0, 0, 0, flight_time, relative=True)
    time.sleep(flight_time)

    commander.go_to(0, -box_size, 0, 0, flight_time, relative=True)
    time.sleep(flight_time)
    
    # reset light mode
    cf.param.set_value("ring.effect", 0)


# ----------------------------- box parameters and function ------------------------------------
box_size = 0.4  #m
box_duration = 1.0  #s

#go_to(x, y, z, yaw, duration_s, relative=False, linear=False,
cf1_coords = [
    # space out horizontally            #LED Mode
    (0.0, 0.0, -box_size/2, box_duration, 0),
    # fly square
    (0.0, -box_size, 0.0, box_duration, 2),
    (-box_size, 0.0, 0.0, box_duration, 2),
    (0.0, box_size, 0.0, box_duration, 2),
    (box_size, 0.0, 0.0, box_duration, 2),
    # remove-horizontal space out
    (0.0, 0.0, box_size/2, box_duration, 2),
    # time after finished & reset lights
    (0.0, 0.0, 0.0, 2.0, 0)
]


# dictionary: drone to sequence
box_args = {
    uris[0]: [cf1_coords]
}

def box_sequence(scf: SyncCrazyflie, sequence):
    """ function and parameters for flying a big square - with individual commands per crazyflie """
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
    
    # reset light mode
    cf.param.set_value("ring.effect", 0)



# ----------------------------- spiral parameters and function ------------------------------------
spiral_size_t0          = 0.4   #m
spiral_size_tE          = 0.5   #m
spiral_arc              = 1.57  #rad (...° * pi/180)
spiral_step_duration    = 1.0   #s

#spiral(angle,           r0,             rF,            ascent,         duration_s, sideways=False, clockwise=False)
cf1_coords_spiral = [
    # space out horizontally                                                             #LED Mode
    #(0.0,               0.0,            0.0,           -box_size/2,    spiral_step_duration,   0),
    # fly 90° circle
    (spiral_arc,    spiral_size_t0,     spiral_size_t0,        -0.1,    spiral_step_duration,   2),
    (spiral_arc,    spiral_size_t0,     spiral_size_t0,        -0.1,    spiral_step_duration,   2),
    (spiral_arc,    spiral_size_t0,     spiral_size_t0,        -0.1,    spiral_step_duration,   2),
    (spiral_arc,    spiral_size_t0,     spiral_size_t0,        -0.1,    spiral_step_duration,   2)#,
    # remove-horizontal space out
    #(0.0,               0.0,            0.0,            box_size/2,    spiral_step_duration,   0),
    # time after finished & reset lights
    #(0.0,               0.0,            0.0,                    0.0,            2.0,           0)
]


# dictionary: drone to sequence
spiral_args = {
    uris[0]: [cf1_coords_spiral]
}

def spiral_sequence(scf: SyncCrazyflie, sequence):
    """function and parameters for flying a big spiral with individual commands per crazyflie """
    cf = scf.cf
    
    for arguments in sequence:
        commander = scf.cf.high_level_commander

        # reassign variables
        angle, r0, rF  = arguments[0], arguments[1], arguments[2]
        ascent = arguments[3]
        duration = arguments[4]
        light_effect_mode = arguments[5]

        # change light mode
        cf.param.set_value("ring.effect", light_effect_mode)
        
        # run flight sequence
        commander.spiral(angle, r0, rF, ascent, duration, False)
        time.sleep(duration)

    # reset light mode
    cf.param.set_value("ring.effect", 0)



# ----------------------------- main ------------------------------------
if __name__ == '__main__':
    cflib.crtp.init_drivers()
    factory = CachedCfFactory(rw_cache='./cache')
    
    # calling the swarm api
    with Swarm(uris, factory=factory) as swarm:
        
        # ------ swarm commands with: --------
        # parallel = for all at the same time ("_safe" means one exeption in one thread results in exeption in every thread)
        # sequential = for every one individually
        # ------------------------------------
        
        print('Connected to  crazyflies')
        
        # - activate and deactivate drone status led's
        swarm.parallel_safe(light_check)
        # - wait for stable positions of the drones
        swarm.reset_estimators()
        
        # - start and hover
        print('Start')
        swarm.parallel_safe(take_off)
        
        # - control individual drones
        print('Position initialize quadcopters')
        swarm.parallel_safe(init_pos, args_dict=init_args)
        
        # - small square formation
        print('Square formation')
        swarm.parallel_safe(square_sequence)
        swarm.parallel_safe(box_sequence, args_dict=box_args)
        
        # - small square formation
        print('Spiral formation')
        swarm.parallel_safe(spiral_sequence, args_dict=spiral_args)
        
        # - land and stop
        print('Landing')
        swarm.parallel_safe(land)
        print('Stopped and landed')
