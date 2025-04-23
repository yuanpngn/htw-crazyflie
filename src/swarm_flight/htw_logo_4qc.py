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
Flies the HTW logo as a lightpainting
via swarm manager and high_level_commander - prepared for use with 4 quadcopters 
Meant to be used with lighthouse-deck and led-ring-deck
"""

import logging
import time
import cflib.crtp
from cflib.crazyflie.swarm import CachedCfFactory
from cflib.crazyflie.swarm import Swarm
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie


# set base height for flight
flight_height = 1.3 #m

# addresses of the used quadcopters
# -> to be passed with "[]" to be reachable
uris = [
    'radio://0/80/2M/E7E7E7E7E1',   #cf1
    'radio://0/80/2M/E7E7E7E7E2',   #cf2
    'radio://0/80/2M/E7E7E7E7E3',   #cf3
    'radio://0/80/2M/E7E7E7E7E4'    #cf4
]

# enable logging
logging.basicConfig(level=logging.INFO)


# colors RGB, for use with LED-Light Ring (max. 255 -> 20; min. 0)
colors = {
   "off":    ( 0,  0,  0),
   "white":  (20, 20, 20),
   "orange": (20, 13,  0)   
}


# ------------------ basic functions ----------------------
def light_check(scf):
    scf.cf.param.set_value('led.bitmask', 255)
    time.sleep(2)
    scf.cf.param.set_value('led.bitmask', 0)
    time.sleep(2)

""" --> moved to init
def take_off(scf):
    commander = scf.cf.high_level_commander
    commander.takeoff(flight_height, 2.0)
    time.sleep(3)
"""

def land(scf):
    commander = scf.cf.high_level_commander
    commander.land(0.0, 2.0)
    time.sleep(2)
    commander.stop()

# -- function for flying the drones to their individual starting positions --
# dictionary: add sequence to drone
#        x   -   y   -   z   -  time
init_pos = [
    [(  0.7,   0.25,    0.0,    3.0)],
    [(  0.2,   0.25,    0.0,    3.0)],
    [( -0.3,   0.25,    0.0,    3.0)],
    [( -0.8,   0.25,    0.0,    3.0)]
]

init_args = {
    uris[0]: [init_pos[0]],
    uris[1]: [init_pos[1]],
    uris[2]: [init_pos[2]],
    uris[3]: [init_pos[3]]
}

#     <------ 1 m ----->
#     cf1                   ^
#             ^             :
#     cf2     :X            :
#             :             2
#       < ----+             m
#     cf3  Y                :
#                           :
#     cf4                   ⌄


def init(scf: SyncCrazyflie, sequence):
    
    # takeoff
    commander = scf.cf.high_level_commander
    commander.takeoff(flight_height, 2.0)
    time.sleep(0.5)
    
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
        
        time.sleep(duration)
    
    # set ring-color-mode to solid 
    scf.cf.param.set_value("ring.effect", 7)
    
    
    


# ------------------ flight pattern functions ----------------------

# ---- function and parameters or flying a small square (parallel with all drones) ----
def small_square_sequence(scf):
    box_size = 0.3  #m
    flight_time = 2 #sec

    commander= scf.cf.high_level_commander

    # go_to(x, y, z, yaw, duration_s, relative=False, linear=False, group_mask=ALL_GROUPS
    commander.go_to(box_size, 0, 0, 0, flight_time, relative=True)
    time.sleep(flight_time)


# ---- parameters for flying the HTW Logo with 4 Drones ---- 
letter_height = 0.6  #m
letter_width = 0.3   #m
letter_duration = 10.0  #s   #TODO: change to max time



# ---- letter D ----
#go_to(     x,              y,                      z, (yaw), duration_s, (relative=False), (linear=False)
cf1_koords_line = [                                                                     #LED Colors RGB
    (       0.0,               -letter_height/3,        0.0,    letter_duration*0.1,    colors["off"]   ),
    (       0.0,             -letter_height/1.5,        0.0,    letter_duration*0.2,    colors["orange"]),
    (      -letter_width*0.4,               0.0,        0.0,    letter_duration*0.1,    colors["off"]   ),
    (       letter_width*0.6,               0.0,        0.0,    letter_duration*0.1,    colors["orange"])
]

#spiral(angle,  r0,              rF,                ascent,  duration_s, (sideways=False), clockwise)
cf1_koords_bow = [                                                                          #LED Colors RGB
    (      1.20,    letter_height/2,  letter_height/2,     0.0,    letter_duration*0.2,     False,   colors["orange"]),
    (      1.10,    letter_height/2,  letter_height/2,     0.0,    letter_duration*0.2,     False,   colors["orange"]),
    (       0.0,                0.0,              0.0,     0.0,                    2.0,     False,   colors["off"])
]



# ---- letter W ----
cf2_koords_line = [                                                                  #LED Colors RGB
    (       letter_width/3,     -letter_height,      0.0,    letter_duration*0.25,    colors["white"]),
    (       letter_width/6,      letter_height,      0.0,    letter_duration*0.25,    colors["white"]),
    (       letter_width/12,-letter_height*0.8,      0.0,     letter_duration*0.2,    colors["white"]),
    (       letter_width/6,  letter_height*0.2,      0.0,     letter_duration*0.1,    colors["white"]),
    (       letter_width/6,  letter_height*0.6,      0.0,     letter_duration*0.2,    colors["white"]),
    # time after finished & reset lights
    (       0.0,                            0.0,     0.0,                     2.0,    colors["off"])
]

cf2_koords_bow = [       
    # time after finished & reset lights                                                   #LED Colors RGB
    (       0.0,        0.0,        0.0,        0.0,        2.0,        False,     colors["off"])
]



# ---- letter T ----
cf3_koords_line = [                                                                 #LED Colors RGB
    (       letter_width/2, 0.0,                    0.0,    letter_duration*0.1,    colors["off"]   ),
    (       0.0,           -letter_height,          0.0,    letter_duration*0.3,    colors["white"] ),
    (       0.0,            letter_height,          0.0,    letter_duration*0.2,    colors["off"]   ),
    (      -letter_width/2, 0.0,                    0.0,    letter_duration*0.1,    colors["off"]   ),
    (       letter_width,   0.0,                    0.0,    letter_duration*0.3,    colors["white"] ),
    # time after finished & reset lights
    (       0.0,            0.0,                    0.0,                    2.0,    colors["off"]   )
]

cf3_koords_bow = [       
    # time after finished & reset lights                                            #LED Colors RGB
    (       0.0,        0.0,        0.0,        0.0,        2.0,        False,      colors["off"])
]


# ---- letter H ----
cf4_koords_line = [                                                                 #LED Colors RGB
    (       0.0,             -letter_height,        0.0,    letter_duration*0.3,    colors["white"] ),
    (       0.0,            letter_height/2,        0.0,    letter_duration*0.1,    colors["off"]   ),
    (       letter_width,               0.0,        0.0,    letter_duration*0.2,    colors["white"] ),
    (       0.0,           -letter_height/2,        0.0,    letter_duration*0.1,    colors["off"]   ),
    (       0.0,              letter_height,        0.0,    letter_duration*0.3,    colors["white"] ),
    # time after finished & reset lights
    (       0.0,                        0.0,        0.0,                    2.0,    colors["off"]   )
]

cf4_koords_bow = [       
    # time after finished & reset lights                                            #LED Colors RGB
    (       0.0,        0.0,        0.0,        0.0,        2.0,        False,      colors["off"])
]


# ---- sequences to quadcopters ----
# dictionary: quadcopters to sequence
logo_lines = {
    uris[0]: [cf1_koords_line],
    uris[1]: [cf2_koords_line],
    uris[2]: [cf3_koords_line],
    uris[3]: [cf4_koords_line]
}
# dictionary: quadcopters to sequence
logo_bows = {
    uris[0]: [cf1_koords_bow],
    uris[1]: [cf2_koords_bow],
    uris[2]: [cf3_koords_bow],
    uris[3]: [cf4_koords_bow]
}


# ---- functions ----
def fly_logo_go(scf: SyncCrazyflie, sequence):
    cf = scf.cf
    
    for arguments in sequence:
        commander = scf.cf.high_level_commander

        # reassign variables
        x, y, z  = arguments[0], arguments[1], arguments[2]
        duration = arguments[3]
        rgb = arguments[4]
        r,g,b = rgb[0], rgb[1], rgb[2]

        # print to console
        print('Setting position {} to cf {}'.format((x, y, z), cf.link_uri))
        
        
        # set ring-color-mode to solid 
        scf.cf.param.set_value("ring.effect", 7)
    
        # change light
        print(f"Setze LED-Ring: Red {r}, Green {g}, Blue {b}s")
        scf.cf.param.set_value( "ring.solidRed"  , r)
        scf.cf.param.set_value( "ring.solidGreen", g)
        scf.cf.param.set_value( "ring.solidBlue" , b)
        
        # run flight sequence
        commander.go_to(x, y, z, 0, duration, relative=True)
        time.sleep(duration)
        

def fly_logo_spiral(scf: SyncCrazyflie, sequence):
    cf = scf.cf
    
    for arguments in sequence:
        commander = scf.cf.high_level_commander

        # reassign variables
        angle, r0, rF  = arguments[0], arguments[1], arguments[2]
        ascent = arguments[3]
        duration = arguments[4]
        direction = arguments[5]
        rgb = arguments[6]
        r,g,b = rgb[0], rgb[1], rgb[2]


        # set ring-color-mode to solid 
        scf.cf.param.set_value("ring.effect", 7)
    
        # change light
        print(f"Setze LED-Ring: Red {r}, Green {g}, Blue {b}s")
        scf.cf.param.set_value( "ring.solidRed"  , r)
        scf.cf.param.set_value( "ring.solidGreen", g)
        scf.cf.param.set_value( "ring.solidBlue" , b)
        
        
        # run flight sequence
        commander.spiral(angle, r0, rF, ascent, duration, False, direction)
        time.sleep(duration)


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
            
            print('Connected to  Crazyflies')
            # - activate and deactivate drone status led's
            swarm.parallel_safe(light_check)
            # - wait for stable positions of the drones
            swarm.reset_estimators()
            
            
            # - start and hover
            print('Start')
            #swarm.parallel_safe(take_off)
            
            # - control individual drones
            print('Position Initialize Drones')
            swarm.parallel_safe(init, init_args)
            
            
            
            # -------------
            # - fly logo
            swarm.parallel_safe(fly_logo_go, logo_lines)
            swarm.parallel_safe(fly_logo_spiral, logo_bows)
            # -------------
            
            
            # - land and stop
            print('Landing')
            swarm.parallel_safe(land)
            print('Stopped and Landed')


        except Exception as e:
            print(e)
            land(swarm)