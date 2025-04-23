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
This file serves a s an testing file for the idea to combine the parameterization of the go_to command an spiral command 
into one helper function

!!! This file is currently untested !!!
"""

import logging
import time
import math
import cflib.crtp
from cflib.crazyflie.swarm import CachedCfFactory
from cflib.crazyflie.swarm import Swarm
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie

# ----------------- global variables ---------------
# set base height for flight
flight_height = 1.0 #m

# setting the radio link for communication with the quadcopter
# -> to be passed with "[]" as a list to be reachable
uris = [
    'radio://0/80/2M/E7E7E7E7E1',   #cf0
    'radio://0/80/2M/E7E7E7E7E3'    #cf1
    #...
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

# function and parameters for flying the drones to their starting positions --
#        x   -   y   -   z   -  time
init_pos = [
    [(  0.2,    0.0,    0.0,    3.0)],
    [( -0.2,   -0.4,    0.0,    3.0)]
    #...
]

# dictionary: add sequence to drone
init_args = {
    uris[0]: [init_pos[0]],
    uris[1]: [init_pos[1]]
    #...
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


# convert coordinates / parameters to dictionaries for inputting into high_level_commander functions for 4 Drones
def to_dict4(coordinates : list):
    """
    Helper function:
    this function is used, because the individual drones each need a list with points connected with their uri to be individually 
    flown by the high_level_commander. The function converts the list into a dictionary and distributes it to all 4 drone
    """
    
    pos_dict = {
        uris[0]: [coordinates[0]],
        uris[1]: [coordinates[1]],
        uris[2]: [coordinates[2]],
        uris[3]: [coordinates[3]]
    }
    
    print("-to dict individual")  
    print("   ->  dict: " + str(pos_dict))
    return pos_dict



# ------------------- just some testing values and parameters ----------
height = 0.8            # Base operational height
radius = 0.3            # Base area for flight patterns as radius
offset = 0.1            # Base offset distance for passing pattern 
height_diff = 0.2       # Base height difference for flight patterns
dur = 5                 # Base duration time

# Yaw orientations of the drones for helix init [rad] = (...° * pi/180)
yaw_helix_cf1 = (135 * math.pi) / 180   # Facing to 135°
yaw_helix_cf2 = ( 45 * math.pi) / 180   # Facing to 45°
yaw_helix_cf3 = (225 * math.pi) / 180   # Facing to 225°
yaw_helix_cf4 = (315 * math.pi) / 180   # Facing to 315°

# circle segments in rad
circle = 2*math.pi          # full circle
circle_2 = math.pi          # Segment of 180°
circle_4 = math.pi * 0.5    # Segment of  90°
circle_3 = math.pi * (2/3)  # segment of 120°
circle_6 = math.pi * (1/3)  # segment of  60°

ascend1 = height_diff
ascend2 = height_diff/2

#    mov_type ["go_to"],      x [m],                         y [m],                         z [m],         yaw [rad],   duration [s],       relative,     linear (flying and turning together)
params_1_go_to = [                                                                                                                                                             # LED Mode
    [(        "go_to",          radius*1.5,                   radius*1.5,             height+height_diff,     yaw_helix_cf1,              2,          False,         True,        0)],
    [(        "go_to",          radius*1.5,                  -radius*1.5,             height+height_diff,     yaw_helix_cf2,              2,          False,         True,        0)],
    [(        "go_to",         -radius*1.5,                   radius*1.5,             height+height_diff,     yaw_helix_cf3,              2,          False,         True,        0)],
    [(        "go_to",         -radius*1.5,                  -radius*1.5,             height+height_diff,     yaw_helix_cf4,              2,          False,         True,        0)]
]

#     mov_type ["spiral"],     angle [rad],    d_t0 (diameter start) [m],        d_te (diameter end) [m],        ascent [m],   duration [s],       sideways,     clockwise,
params_2_spiral = [                                                                                                                                                            # LED Mode
    [(        "spiral",             circle,                       radius,                         radius,          -ascend1,          dur/2,          False,         False,        0)],
    [(        "spiral",             circle,                       radius,                         radius,           ascend1,          dur/2,          False,         False,        0)],
    [(        "spiral",             circle,                       radius,                         radius,        -ascend1*2,          dur/2,          False,         False,        0)],
    [(        "spiral",             circle,                       radius,                         radius,         ascend1*2,          dur/4,          False,         False,        0)]
]

#     ["go_to"/"spiral"], ...
params_3_mixed = [                                                                                                                                          # LED Mode
    [(        "spiral",             circle,                radius-offset,                   radius-offset,        ascend1*2,        dur/1.5,          False,         False,        0),
     (        "spiral",             circle,                radius-offset,                   radius-offset,       -ascend1*2,        dur/1.5,          False,         False,        0),
     (         "go_to",         radius*1.5,                   radius*1.5,              height+height_diff,    yaw_helix_cf1,              2,          False,          True,        0)],
    [(        "spiral",             circle,                radius-offset,                   radius-offset,        ascend1*2,        dur/1.5,          False,         False,        0),
     (        "spiral",             circle,                radius-offset,                   radius-offset,       -ascend1*2,        dur/1.5,          False,         False,        0),
     (         "go_to",         radius*1.5,                  -radius*1.5,              height+height_diff,    yaw_helix_cf2,              2,          False,          True,        0)],
    [(        "spiral",             circle,                radius-offset,                   radius-offset,        ascend1*2,        dur/1.5,          False,         False,        0),
     (        "spiral",             circle,                radius-offset,                   radius-offset,       -ascend1*2,        dur/1.5,          False,         False,        0),
     (         "go_to",        -radius*1.5,                   radius*1.5,              height+height_diff,    yaw_helix_cf3,              2,          False,          True,        0)],
    [(        "spiral",             circle,                radius-offset,                   radius-offset,        ascend1*2,        dur/1.5,          False,         False,        0),
     (        "spiral",             circle,                radius-offset,                   radius-offset,       -ascend1*2,        dur/1.5,          False,         False,        0),
     (         "go_to",        -radius*1.5,                  -radius*1.5,              height+height_diff,    yaw_helix_cf4,              2,          False,          True,        0)]
]

# ------------------------------------------------------------------------
# perform one step of the flight pattern
def prepare_movement(scf: SyncCrazyflie, step_coordinates):
    """
    Helper function:
    this function is used to parametrize the go_to and spiral-commands from a dictionary of parameters
    """
    
    commander = scf.cf.high_level_commander
    cf = scf.cf
    
    print("-prepare to spiral")
    #print(step_coordinates)
    
    # not empty dictionary, do:
    if len(step_coordinates[0]) != 0:
        
        # extract parameters from dictionary
        for arguments in step_coordinates:
            # extract move-type from dictionary
            mov_type = arguments[0]
            
            # differentiate between move-types
            if (mov_type == "go_to"):
                
                # extract command parameters from drone-coordinate dictionary
                x, y, z, yaw, time_dur, rel, lin  = arguments[1], arguments[2], arguments[3], arguments[4], arguments[5], arguments[6], arguments[7]
                led_mode = arguments[8]
                
                # change light mode
                cf.param.set_value("ring.effect", led_mode)
                
                print("go to:       x:{:.2f},    y:{:.2f},   z:{:.2f},   yaw:{:.2f},   time:{},   rel={},   lin={}".format(x, y, z, yaw, time_dur, rel, lin))
                # move drone with parameters in a straight path
                commander.go_to(x, y, z, yaw, time_dur, rel, lin)
                time.sleep(time_dur)
            
            
            # differentiate between move-types
            elif (mov_type == "spiral"):
                
                # extract command parameters from cf-parameter dictionary
                angle, r0, rF, ascent, time_dur, sideways, clockwise = arguments[1], arguments[2], arguments[3], arguments[4], arguments[5], arguments[6], arguments[7]
                led_mode = arguments[8]
                
                # change light mode
                cf.param.set_value("ring.effect", led_mode)
                
                print("spiral:      angle:{:.2f},    r_0:{:.2f},   r_F:{:.2f},   ascent:{:.2f},   time:{},   sidew={},   clockw={}".format(angle, r0, rF, ascent, time_dur, sideways, clockwise))
                # move quadcopter with parameters on a circular path
                commander.spiral(angle, r0, rF, ascent, time_dur, sideways, clockwise)
                time.sleep(time_dur)

    # empty dictionary, do:
    else:
        print("No commands: wait on place")
        time.sleep(1)

# ------------------------------------------------------------------------



# simple flight function
def helix1_run(swarm: Swarm, count):
    print('-Run pattern')
    
    for i in range(count):
        print('fly all mixed')
        swarm.parallel_safe(prepare_movement, to_dict4(params_1_go_to))
        swarm.parallel_safe(prepare_movement, to_dict4(params_2_spiral))
        swarm.parallel_safe(prepare_movement, to_dict4(params_3_mixed))
        


# ------------- main -----------------
if __name__ == '__main__':
    cflib.crtp.init_drivers()
    factory = CachedCfFactory(rw_cache='./cache')
    
    # swarm 
    with Swarm(uris, factory=factory) as swarm:
        
        # when an exception is thrown, all cf's land safely
        try:
                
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
            print('Position initialize drones')
            swarm.parallel_safe(init_pos, args_dict=init_args)
            
            # - small square formation
            print('Fly mixed sequence')
            #swarm.parallel_safe(big_square_sequence, args_dict=square_args)
            
            # - land and stop
            print('Landing')
            swarm.parallel_safe(land)
            print('Stopped and landed')
            
            
        except Exception as e:
            print(e)
            land(swarm)
