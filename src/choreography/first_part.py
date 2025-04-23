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
First part of the choreography
Meant to be used with lighthouse-deck and led-ring-deck

This file is heavily commented and serves as a guide for how a complex choreography could be constructed
and completely uses dictionarys - for clarity mostly with only one set of parameters per quadcopter per dictionary
"""

import time
import math
from cflib.crazyflie.swarm import Swarm
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie


# ------------------- Base values for operational area ---------------------------
height = 0.8            # Base operational height
radius = 0.3            # Base area for flight patterns as radius
offset = 0.1            # Base offset distance for passing pattern 
height_diff = 0.2       # Base height difference for flight patterns
dur = 5                 # Base duration time


# ---------------------- flight pattern coordinate declarations for each individual step----------------------
"""
# -- Square Formation --
"""
# Yaw orientations of the drones for square init [rad] = (...° * pi/180)
yaw_square_cf1 = math.pi         # Facing to 180°
yaw_square_cf2 = (math.pi*0.5)   # Facing to 90°
yaw_square_cf3 = (math.pi*1.5)   # Facing to 270°
yaw_square_cf4 = 0               # Facing to 0°

"""Blueprint for a list with points. Each set/line contains all parameters/coordinates for one quadcopter. 
   (Attention: list needs to be convertet into dictionary to be used!)

example_multiple_drones_single_line = [
#cf1    [(               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0)],
#cf2    [(               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0)],
#cf3    [(               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0)],
#cf4    [(               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0)]
]

"""
                                                                                                            #(abs doasnt care for drone orientation)
#                x [m],                    y [m],              z [m],          yaw [rad], duration [s],       relative,         linear (flying and turning together)
coord_square_init = [                                                                                                                   # LED Mode
    [(          radius,                   radius,             height,     yaw_square_cf1,            2,         False,         True,        0)],
    [(          radius,                  -radius,             height,     yaw_square_cf2,            2,         False,         True,        0)],
    [(         -radius,                   radius,             height,     yaw_square_cf3,            2,         False,         True,        0)],
    [(         -radius,                  -radius,             height,     yaw_square_cf4,            2,         False,         True,        0)]
]

yaw_delta = math.pi*0.5  # Turning 90° 
coord_square_move1 = [
    [(       -radius*2,                          0,                  0,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                   radius*2,                  0,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                  -radius*2,                  0,        yaw_delta,        dur/4,          True,         True,        0)],
    [(        radius*2,                          0,                  0,        yaw_delta,        dur/4,          True,         True,        0)]
]

coord_square_move2 = [
    [(               0,                  -radius*2,                  0,        yaw_delta,        dur/4,          True,         True,        0)],
    [(       -radius*2,                          0,                  0,        yaw_delta,        dur/4,          True,         True,        0)],
    [(        radius*2,                          0,                  0,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                   radius*2,                  0,        yaw_delta,        dur/4,          True,         True,        0)]
]

coord_square_move3 = [
    [(        radius*2,                          0,                  0,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                  -radius*2,                  0,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                   radius*2,                  0,        yaw_delta,        dur/4,          True,         True,        0)],
    [(       -radius*2,                          0,                  0,        yaw_delta,        dur/4,          True,         True,        0)]
]

coord_square_move4 = [
    [(               0,                   radius*2,                  0,        yaw_delta,        dur/4,          True,         True,        0)],
    [(        radius*2,                          0,                  0,        yaw_delta,        dur/4,          True,         True,        0)],
    [(       -radius*2,                          0,                  0,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                  -radius*2,                  0,        yaw_delta,        dur/4,          True,         True,        0)]
]

coord_square_in_up = [
    [(               0,                        0,               height_diff,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                        0,               height_diff,        yaw_delta,        dur/4,          True,         True,        0)]
]

coord_square_up1 = [
    [(               0,                        0,             height_diff*2,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                        0,            -height_diff*2,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                        0,            -height_diff*2,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                        0,             height_diff*2,        yaw_delta,        dur/4,          True,         True,        0)]
]

coord_square_up2 = [
    [(               0,                        0,            -height_diff*2,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                        0,             height_diff*2,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                        0,             height_diff*2,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                        0,            -height_diff*2,        yaw_delta,        dur/4,          True,         True,        0)]
]

coord_square_en_up = [
    [(               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                        0,               0,                  yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                        0,               0,                  yaw_delta,        dur/4,          True,         True,        0)],
    [(               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0)]
]

"""Blueprint for an List with multiple points per quadcopter. Each set of [] contains all parameters/coordinates for one quadcopter and the lines of () are
   individual sets of parameters/coordinates.
   (Attention: list needs to be convertet into distionary to be used!)

example_multiple_drones_multiple_lines = [
#cf1    [(               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0),
         (               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0),
         (               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0)],
         
#cf2    [(               0,                        0,               0,                  yaw_delta,        dur/4,          True,         True,        0),
         (               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0),
         (               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0)],
         
#cf3    [(               0,                        0,               0,                  yaw_delta,        dur/4,          True,         True,        0),
         (               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0),
         (               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0)],
         
#cf4    [(               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0),
         (               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0),
         (               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0)]
]

"""

"""Blueprint for an List with multiple points for one quadcopter. Each set of () are individual sets/lines of parameters/coordinates.
   (Attention: list needs to be convertet into distionary to be used!)

example_single_drone_multiple_lines = [
#cf1    [(               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0),
         (               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0),
         (               0,                        0,              -height_diff,        yaw_delta,        dur/4,          True,         True,        0)],
]

"""        

"""
# -- Helix Formation --
"""
# Yaw orientations of the drones for helix init [rad] = (...° * pi/180)
yaw_helix_cf1 = (135 * math.pi) / 180   # Facing to 135°
yaw_helix_cf2 = ( 45 * math.pi) / 180   # Facing to 45°
yaw_helix_cf3 = (225 * math.pi) / 180   # Facing to 225°
yaw_helix_cf4 = (315 * math.pi) / 180   # Facing to 315°

#                    x [m],                         y [m],                         z [m],         yaw [rad],   duration [s],       relative,     linear (flying and turning together)
coord_helix_init = [                                                                                                                                        # LED Mode
    [(          radius*1.5,                   radius*1.5,             height+height_diff,     yaw_helix_cf1,              2,          False,         True,        0)],
    [(          radius*1.5,                  -radius*1.5,             height+height_diff,     yaw_helix_cf2,              2,          False,         True,        0)],
    [(         -radius*1.5,                   radius*1.5,             height+height_diff,     yaw_helix_cf3,              2,          False,         True,        0)],
    [(         -radius*1.5,                  -radius*1.5,             height+height_diff,     yaw_helix_cf4,              2,          False,         True,        0)]
]

# circle segments in rad
circle = 2*math.pi          # full circle
circle_2 = math.pi          # Segment of 180°
circle_4 = math.pi * 0.5    # Segment of  90°
circle_3 = math.pi * (2/3)  # segment of 120°
circle_6 = math.pi * (1/3)  # segment of  60°

ascend1 = height_diff
ascend2 = height_diff/2

#    (if angle =  +..., drone always turns to the left)
#                angle [rad],  d_t0 (diameter start) [m],  d_te (diameter end) [m],       ascent [m], duration [s],      sideways,    clockwise,
coord_helix_rot1 = [                                                                                                                                   # LED Mode
    [(               circle,                   radius,                          radius,       -ascend1,        dur/2,          False,         False,        0)],
    [(               circle,                   radius,                          radius,        ascend1,        dur/2,          False,         False,        0)],
    [(               circle,                   radius,                          radius,     -ascend1*2,        dur/2,          False,         False,        0)],
    [(               circle,                   radius,                          radius,      ascend1*2,        dur/4,          False,         False,        0)]
]

coord_helix_rot2 = [                                                                                                                                   # LED Mode
    [(               circle,            radius-offset,                   radius-offset,      ascend1*2,      dur/1.5,          False,         False,        0),
     (               circle,            radius-offset,                   radius-offset,     -ascend1*2,      dur/1.5,          False,         False,        0)],
    [(               circle,            radius-offset,                   radius-offset,      ascend1*2,      dur/1.5,          False,         False,        0),
     (               circle,            radius-offset,                   radius-offset,     -ascend1*2,      dur/1.5,          False,         False,        0)],
    [(               circle,            radius-offset,                   radius-offset,      ascend1*2,      dur/1.5,          False,         False,        0),
     (               circle,            radius-offset,                   radius-offset,     -ascend1*2,      dur/1.5,          False,         False,        0)],
    [(               circle,            radius-offset,                   radius-offset,      ascend1*2,      dur/1.5,          False,         False,        0),
     (               circle,            radius-offset,                   radius-offset,     -ascend1*2,      dur/1.5,          False,         False,        0)]
]


coord_helix_hel_cf1 = [                                                                                                                           # LED Mode
    [(               circle_2,                 radius,                      radius,           0,        dur/2,          False,         False,        0),
     (                      0,                      0,                           0,         0.6,        dur/2,          False,         False,        0),
     (               circle_2,               radius/2,                    radius/2,    -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,                 radius,                  radius*1.1,    -ascend2,        dur/2,          False,         False,        0)],
    [(                      0,                      0,                           0,           0,        dur/2,          False,         False,        0)],
    [(                      0,                      0,                           0,           0,        dur/2,          False,         False,        0)],
    [(                      0,                      0,                           0,           0,        dur/2,          False,         False,        0)]
    #  (               circle_2,               radius/2,                    radius/2,        -0.2,        dur/2,          False,         False,        0),
    #  (               circle_2,               radius,                    radius*1.1,        -0.2,        dur/2,          False,         False,        0),
    #  (               circle_2,               radius*1.1,                radius*1.1,        -0.2,        dur/2,          False,         False,        0),
    #  (               circle_2,               radius*1.1,                radius*1.1,        -0.2,        dur/2,          False,         False,        0),
    #  (               circle_2,               radius*1.1,                    radius,        -0.2,        dur/2,          False,         False,        0),
    #  (               circle_2,               radius/2,                    radius/2,        -0.2,        dur/2,          False,         False,        0),
    #  (                      0,                      0,                           0,         1.0,        dur/2,          False,         False,        0)]
]

coord_helix_hel_cf2 = [
    [(               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0)],
    [(               circle_2,                 radius,                      radius,           0,        dur/2,          False,         False,        0),
     (               circle_4,                      0,                           0,         0.6,        dur/2,          False,         False,        0),
     (               circle_2,               radius/2,                    radius/2,        -ascend2,        dur/2,          False,         False,        0)],
    [(                      0,                      0,                           0,           0,        dur/2,          False,         False,        0)],
    [(                      0,                      0,                           0,           0,        dur/2,          False,         False,        0)]
]

coord_helix_hel_cf3 = [
    [(               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0)],
    [(               circle_3,                 radius,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0)],
    [(               circle_2,                 radius,                      radius,           0,        dur/2,          False,         False,        0),
     (    circle_2 + circle_4,                      0,                           0,         0.6,        dur/2,          False,         False,        0),
     (                      0,                      0,                           0,           0,        dur/2,          False,         False,        0)],
    [(                      0,                      0,                           0,           0,        dur/2,          False,         False,        0)]
]

coord_helix_hel_cf4 = [
    [(               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,             radius*1.1,                      radius,        -ascend2,        dur/2,          False,         False,        0)],
    [(               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0)],
    [(               circle_2,               radius/2,                    radius/2,        -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,                 radius,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0),
     (                      0,                      0,                           0,               0,        dur/2,          False,         False,        0)],
    [(                 circle,           2*radius*1.5,                2*radius*1.5,               0,      dur*1.5,          False,         False,        0)]   # raus, weil fliegt durch die kante, weil sie die verbindung verliert
    #[(                      0,                      0,                           0,               0,        dur/2,          False,         False,        0)]   # nichts
]

coord_helix_hel_all = [
    [(               circle_2,               radius/2,                    radius/2,        -ascend2,        dur/2,          False,         False,        0),
     (                      0,                      0,                           0,             1.0,        dur/2,          False,         False,        0),
     (               circle_2,               radius/2,                    radius/2,        -ascend2,        dur/2,          False,         False,        0)],
    [(               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0)],
    [(               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0),
     (               circle_3,             radius*1.1,                  radius*1.1,        -ascend2,        dur/2,          False,         False,        0)],
    [(                 circle,           2*radius*1.5,                2*radius*1.5,               0,      dur*1.5,          False,         False,        0)]   # raus, weil fliegt durch die kante, weil sie die verbindung verliert
    #[(                      0,                      0,                           0,               0,        dur/2,          False,         False,        0)]   # nichts
]


# ---------------------------------- functions ----------------------------------------

# enable and disable drone lights and disable light ring
def light_check (swarm: Swarm):
    
    def light_checking(scf):
        # position lights blink
        print("-Blinking positional lights")
        
        scf.cf.param.set_value('led.bitmask', 255)
        time.sleep(2)
        scf.cf.param.set_value('led.bitmask', 0)
        time.sleep(0.2)
        
        # disable light deck
        scf.cf.param.set_value('ring.effect', 0)
        print('-Disabled light ring')

    swarm.parallel_safe(light_checking)


# start all the drones and bring to flight height
def takeoff(swarm: Swarm):
        
    def take_off(scf):
        print('-Taking off')
        
        commander = scf.cf.high_level_commander
        commander.takeoff(height, 2.0)
        time.sleep(3)
    
    swarm.parallel_safe(take_off)


# start all the drones and stop operation
def land(swarm: Swarm):
    
    def landing(scf):
        print('-Landing')
        
        commander = scf.cf.high_level_commander
        commander.land(0.0, 2.0)
        time.sleep(2)
        commander.stop()
        
        print('-Stopped and Disconected from Crazyflies')
    
    swarm.parallel_safe(landing)

# -- helper functions --   

# convert coordinates / parameters to dictionaries for inputting into high_level_commander functions for 2 Drones
#def to_dict2(coord):
#    """this function is used, because the individual drones each need a list with points connected with their uri to be individually 
#    flown by the high_level_commander"""
#    pos = {
#        uris[0]:[coord[0]],
#        uris[2]:[coord[2]]
#    }
#    return pos


# convert coordinates / parameters to dictionaries for inputting into high_level_commander functions for 4 Drones
def to_dict4(coordinates : list):
    """ Helper function:
    this function is used, because the individual drones each need a list with points connected with their uri to be individually 
    flown by the high_level_commander. The function converts the list into a dictionary and distributes it to all 4 drones"""
    
    pos_dict = {
        uris[0]: [coordinates[0]],
        uris[1]: [coordinates[1]],
        uris[2]: [coordinates[2]],
        uris[3]: [coordinates[3]]
    }
    
    print("-to dict individual")  
    print("   ->  dict: " + str(pos_dict))
    return pos_dict


# convert coordinates / parameters to dictionaries for inputting into high_level_commander function for 1 Drones
def to_dict1(coordinates : list, crazyflie_number : int):
    """ Helper function:
    ONLY FOR ONE DRONE FOR FASTER TESTING WITHOUT ALL OF THEM
    this function is used, because the individual drones each need a list with points connected with their uri to be individually 
    flown by the high_level_commander. The function uses the number parameter to give one list to one drone. Can also be used for longer lists, with multiple commands"""
    
    pos_dict = {
        uris[0]: [[()]],
        uris[1]: [[()]],
        uris[2]: [[()]],
        uris[3]: [[()]]
    }
    
    crazyflie_num = crazyflie_number - 1 
    
    # check if number is in range of the available crazyflies
    if ( 0 <= (crazyflie_num) <= len(uris) ):
      
        pos_dict.update({
            uris[crazyflie_num]: [coordinates[crazyflie_num]]
        })
     
        print(f"-to dict for drone cf{crazyflie_num}")  
        print("   ->  dict: " + str(pos_dict))
        return pos_dict
    
    else:
        print(f"Number out of range, select a crazyflie number in the existing range of: 0 <= ... <= {len(uris)} !")


# convert one line of coordinates / parameters to dictionaries for inputting into high_level_commander functions for all 4 Drones
def to_dict_all(coordinates : list):
    """
    Helper function:
    this function is used, because the individual drones each need a list with points connected with their uri to be individually 
    flown by the high_level_commander. The function uses the number parameter to give one list to all 4 drones. Can also be used
    for longer lists, with multiple commands
    """
    
    pos_dict = {
        uris[0]: [coordinates[0]],
        uris[1]: [coordinates[0]],
        uris[2]: [coordinates[0]],
        uris[3]: [coordinates[0]]
    }
    
    print("-to dict for all")  
    print("   ->  dict: " + str(pos_dict))
    return pos_dict

    
# perform one step of the square pattern
def prepare_go_to(scf: SyncCrazyflie, step_coordinates):
    """
    Helper function:
    this function is used to parametrize the go_to-command from the dictionary
    flown by the high_level_commander
    """
    
    commander = scf.cf.high_level_commander
    cf = scf.cf
    
    print("-prepare to go")
    #print(step_coordinates)
    
    # not empty dictionary, do:
    if len(step_coordinates[0]) != 0:
        
        # extract parameters from dictionary
        for arguments in step_coordinates:
            
            # extract command parameters from drone-coordinate dictionary
            x, y, z  = arguments[0], arguments[1], arguments[2]
            yaw, time_dur, rel, lin = arguments[3], arguments[4], arguments[5], arguments[6]
            led_mode = arguments[7]
            
            # change light mode
            cf.param.set_value("ring.effect", led_mode)
            
            # move drone with parameters in a straight path
            """ 
            The go_to command is used for straight movement
            
            x,y,z    - the target coordinates
            yaw      - defines how the cf will be rotated after the command ended
            time     - how long the movement takes
            relative - if using relative(facing direction => new x, left => y, z = same) or absolute(coordinate system from LH setup) coordinates 
            linear   - interpolating with flying and turning together, or not
               
            The time.sleep call is required afterwards, because the command is non blocking and would allow other commands 
            to try to interact with the quadcopter while it is busy
            """
                
            print("go to:       x:{:.2f},    y:{:.2f},   z:{:.2f},   yaw:{:.2f},   time:{},   rel={},   lin={}".format(x, y, z, yaw, time_dur, rel, lin))
            commander.go_to(x, y, z, yaw, time_dur, rel, lin)
            time.sleep(time_dur)
            
    # empty dictionary, do:
    else:
        print("No commands: Wait on spot")
        commander.go_to(0, 0, 0, 0, 1, True, False)
        time.sleep(1)


# perform one step of the helix pattern
def prepare_spiral(scf: SyncCrazyflie, step_coordinates):
    """
    Helper function:
    this function is used to parametrize the spiral-command from the dictionary
    flown by the high_level_commander
    """

    commander = scf.cf.high_level_commander
    cf = scf.cf
    
    print("-prepare to spiral")
    #print(step_coordinates)
    
    # not empty dictionary, do:
    if len(step_coordinates[0]) != 0:
        
        # extract parameters from dictionary
        for arguments in step_coordinates:
            
            # extract command parameters from drone-coordinate dictionary
            angle, r0, rF  = arguments[0], arguments[1], arguments[2]
            ascent, time_dur = arguments[3], arguments[4]
            sideways, clockwise = arguments[5], arguments[6]
            
            led_mode = arguments[7]
            
            # change light mode
            cf.param.set_value("ring.effect", led_mode)
            
            # move drone with parameters in a circular path
            """ 
            The spiral command points always to the left of the quadcopter (relative Y-Axis) and therefore it is highly recommended 
            to use a go_to command beforehand, for preparing the relative quadcopter-coordinate system 
            (especially turning - for the center point of the circle to be located where you want it!!!)

            angle     - lenght of path (in rad, with max. 360° -> 2*pi!)
            r_0       - starting radius - points always to the left of the quadcopter (relative Y-Axis)
            r_F       - final radius after path has ended 
            ascent    - height difference after path has ended (+/-)
            time      - how long the movement takes
            sideways  - if the quadcopter turns relative to the center of the circle or stays straight to the absolute coordinate system ans doesn't turn
            clockwise - turning direction (negative values = quadcopter flys backwards) 
               
            The time.sleep is required afterwards, because the command is non blocking and would allow other commands 
            to try to interact with the quadcopter while it is busy
            """
                
            print("spiral:      angle:{:.2f},    r_0:{:.2f},   r_F:{:.2f},   ascent:{:.2f},   time:{},   sidew={},   clockw={}".format(angle, r0, rF, ascent, time_dur, sideways, clockwise))
            # run flight sequence
            commander.spiral(angle, r0, rF, ascent, time_dur, sideways, clockwise)
            time.sleep(time_dur)

    # empty dictionary, do:
    else:
        print("No commands: Wait on place")
        commander.go_to(0, 0, 0, 0, 1, True, False)
        time.sleep(1)

# -- custom pattern functions --

"""
def fly_all(swarm: Swarm):

    # Blueprint for another way to let all quadcopters perform one sets/lines of parameters/coordinates. 
    # (Can be also achieved more elegantly by using the costum to_dict_all- and the prepare_go_to-function with one set of parameters, 
    # instead of inputting it directly into the go_to-command.)
    
    def test_simultaneously(scf:SyncCrazyflie):
        # Command all at once
        commander= scf.cf.high_level_commander

        # go_to(         x,   y, z, yaw, duration_s, relative=False, linear=False, group_mask=ALL_GROUPS
        commander.go_to(-0.5, 0, 1, 0.5, 2, relative=False)
        time.sleep(2)
    
    swarm.parallel_safe(test_simultaneously)
    
"""

# initialize 1st flight pattern
def init_square(swarm: Swarm):
    
    print("-Init square")
    
    # fly to starting points one after another
    init_square_coords = to_dict4(coord_square_init)
    
    swarm.sequential(prepare_go_to, init_square_coords)


# Run the square pattern 1 (simple square without change of levels)
def square1_run(swarm: Swarm, count):
    print('-Run square pattern')
    
    coords_square_m1 = to_dict4(coord_square_move1)
    coords_square_m2 = to_dict4(coord_square_move2)
    coords_square_m3 = to_dict4(coord_square_move3)
    coords_square_m4 = to_dict4(coord_square_move4)
    
    for i in range(count):
        print(f'-> Flying Helix, Round {i+1}/{count}')
        
        print('-> Forward 1')
        swarm.parallel_safe(prepare_go_to, coords_square_m1)
        print('-> Forward 2')
        swarm.parallel_safe(prepare_go_to, coords_square_m2)
        print('-> Forward 3')
        swarm.parallel_safe(prepare_go_to, coords_square_m3)
        print('-> Forward 4')
        swarm.parallel_safe(prepare_go_to, coords_square_m4)


# Run the square pattern 2 (square with one change of levels every 2 steps)
def square2_run(swarm: Swarm, count):
    print('-Run square pattern')
    
    coords_square_iu = to_dict4(coord_square_in_up)
    coords_square_eu = to_dict4(coord_square_en_up)
    
    coords_square_u1 = to_dict4(coord_square_up1)
    coords_square_m1 = to_dict4(coord_square_move1)
    coords_square_m2 = to_dict4(coord_square_move2)
    coords_square_m3 = to_dict4(coord_square_move3)
    coords_square_m4 = to_dict4(coord_square_move4)
    coords_square_u2 = to_dict4(coord_square_up2)
    
    print('-> Init Up')
    swarm.parallel_safe(prepare_go_to, coords_square_iu)
    
    for i in range(count):
        print('-> Forward 1')
        swarm.parallel_safe(prepare_go_to, coords_square_m1)
        print('-> Forward 2')
        swarm.parallel_safe(prepare_go_to, coords_square_m2)
        print('-> Up2')
        swarm.parallel_safe(prepare_go_to, coords_square_u2)
        print('-> Forward 3')
        swarm.parallel_safe(prepare_go_to, coords_square_m3)
        print('-> Forward 4')
        swarm.parallel_safe(prepare_go_to, coords_square_m4)
        print('-> Up1')
        swarm.parallel_safe(prepare_go_to, coords_square_u1)
    
    print('-> End Up')
    swarm.parallel_safe(prepare_go_to, coords_square_eu)


# initialize 2nd flight pattern
def init_helix(swarm: Swarm):   
    
    print("-Init helix")
    
    # fly to starting points one after another
    init_helix_coords = to_dict4(coord_helix_init)
    
    # nacheinander auf spiralen ausgangspositionen fliegen
    swarm.parallel_safe(prepare_go_to, init_helix_coords)


# Run the helix pattern 1 (simple helix around every drone)
def helix1_run(swarm: Swarm, count):
    print('-Run helix pattern')
    
    # coords_helix_r1 = to_dict1(coord_helix_rot1, crazyflie_number=1)
    # coords_helix_r2 = to_dict1(coord_helix_rot2, crazyflie_number=1)
    
    coords_helix_r1 = to_dict4(coord_helix_rot1)
    coords_helix_r2 = to_dict4(coord_helix_rot2)
    
    for i in range(count):
        print('-> Rotate 1')
        swarm.parallel_safe(prepare_spiral, coords_helix_r1)
        swarm.parallel_safe(prepare_spiral, coords_helix_r2)


# Run the helix pattern 2 (simple helix without getting bigger, and one crazyflie circling around)
def helix2_run(swarm: Swarm, count):
    print('-Run helix pattern')
    
    coords_helix_h1 = to_dict4(coord_helix_hel_cf1)
    coords_helix_h2 = to_dict4(coord_helix_hel_cf2)
    coords_helix_h3 = to_dict4(coord_helix_hel_cf3)
    coords_helix_h4 = to_dict4(coord_helix_hel_cf4)
    coords_helix_all = to_dict4(coord_helix_hel_all)
    
    print('-> Positioning in Helix')
    swarm.parallel_safe(prepare_spiral, coords_helix_h1)
    swarm.parallel_safe(prepare_spiral, coords_helix_h2)
    swarm.parallel_safe(prepare_spiral, coords_helix_h3)
    swarm.parallel_safe(prepare_spiral, coords_helix_h4)
    swarm.parallel_safe(prepare_spiral, coords_helix_all)
    
    for i in range(count):
        print(f'-> Flying Helix, Round {i+1}/{count}')
        


# ----------------------------- Runs first part of the choreography -------------------------------------
def run(swarm: Swarm, uris_param):
    global uris
    uris = uris_param   # set variable to parameter
    
    # print status
    print('----- Start of first_part! -----')
    print('-Connected to Crazyflies')
    
    # light_check(swarm)  # activate and deactivate drone status led's      # moved to choreography-main

    # swarm.reset_estimators()  # wait for stable positions of the drones   # moved to choreography-main
    
    # takeoff(swarm)                                                        # moved to choreography-main
    
    
    #------- square ---------
    print('- fly to square starting positions')
    init_square(swarm)
    
    print('- fly square formation')
    square1_run(swarm, count = 1)
    
    time.sleep(1)
    
    print('- fly square formation with more hight changes')
    square2_run(swarm, count = 1)
    
    
    #-------- helix ---------
    print('- fly to helix starting positions') 
    init_helix(swarm)
    
    print('- fly small circles / helix') 
    helix1_run(swarm, count = 1)
    
    time.sleep(1)
    
    print('- fly to helix starting positions') 
    init_helix(swarm)
    
    print('- fly big helix with one drone circling around')
    helix2_run(swarm, count = 1)
    
    print('- fly to helix starting positions') 
    init_helix(swarm)
    
    
    #land(swarm)                          # moved to choreography-main
    
    # print status
    print('----- End of first_part! -----')
    