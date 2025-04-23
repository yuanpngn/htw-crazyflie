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
Second part of the choreography
"""

import time
import math
from cflib.crazyflie.swarm import Swarm
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie

# import uris of used drones to distinguish between them
import choreography
uris = choreography.uris

# base values for operational area
height = 1.0            # Base operational height
radius = 0.6            # Base area for flight patterns as radius
offset = 0.3            # Base offset distance for passing pattern
height_diff = 0.3       # Base height difference for flight patterns
dur = 3                 # Base duration time

# calculated basic yaw orientations in rad
yaw_fro = 0             # Facing to the front
yaw_beh = math.pi       # Facing to the back
yaw_rig = math.pi/2     # Facing to the right
yaw_lef = math.pi*1.5   # Facing to the left

# calculated pyramid pattern yaw orientations in rad 
yaw_pyr_fro =  90 * math.pi/180         # Orientation for rotation of the front drone
yaw_pyr_lef = 225 * math.pi/180         # Orientation for rotation of the bottom left drone
yaw_pyr_rig = 315 * math.pi/180         # Orientation for rotation of the bottom right drone

# pattern options
pyr_repetitions = 2

# coordinates for start of pyramid pattern
coord_pyr_init = {
    uris[0]: [[(          0,                        0,             height,     yaw_fro, dur+2)]],
    uris[1]: [[(     radius,                        0, height-height_diff, yaw_pyr_fro, dur+2)]],
    uris[2]: [[(-(radius/2),  (radius*math.sqrt(3))/2, height-height_diff, yaw_pyr_lef, dur+2)]],
    uris[3]: [[(-(radius/2), -(radius*math.sqrt(3))/2, height-height_diff, yaw_pyr_rig, dur+2)]]
}

# coordinates for start of passing pattern
coord_pas_first_init = {
    uris[0]: [[( radius,  1.5*offset, height, yaw_beh, dur)]],
    uris[1]: [[( radius, -0.5*offset, height, yaw_beh, dur)]],
    uris[2]: [[(-radius,  0.5*offset, height, yaw_fro, dur)]],
    uris[3]: [[(-radius, -1.5*offset, height, yaw_fro, dur)]]
}

# destination coordinates for first pass run
coord_pas_first_pas = {
    uris[0]: [[(-radius,  1.5*offset, height, yaw_beh, dur)]],
    uris[1]: [[(-radius, -0.5*offset, height, yaw_beh, dur)]],
    uris[2]: [[( radius,  0.5*offset, height, yaw_fro, dur)]],
    uris[3]: [[( radius, -1.5*offset, height, yaw_fro, dur)]]
}

# coordinates for start of second pass run
coord_pas_second_init = {
    uris[0]: [[(-radius,  0.5*offset, height-height_diff, yaw_fro, dur)]],
    uris[1]: [[(-radius, -1.5*offset, height-height_diff, yaw_fro, dur)]],
    uris[2]: [[( radius,  1.5*offset, height+height_diff, yaw_beh, dur)]],
    uris[3]: [[( radius, -0.5*offset, height+height_diff, yaw_beh, dur)]]
}

# destination coordinates for second pass run
coord_pas_second_pas = {
    uris[0]: [[( radius,  0.5*offset, height+height_diff, yaw_fro, dur)]],
    uris[1]: [[( radius, -1.5*offset, height+height_diff, yaw_fro, dur)]],
    uris[2]: [[(-radius,  1.5*offset, height-height_diff, yaw_beh, dur)]],
    uris[3]: [[(-radius, -0.5*offset, height-height_diff, yaw_beh, dur)]]
}

# destination coordinates for landing
coord_land_formation = {
    uris[0]: [[( 0.5*radius,  0.5*radius, height, 0, dur+1)]],
    uris[1]: [[( 0.5*radius, -0.5*radius, height, 0, dur+1)]],
    uris[2]: [[(-0.5*radius,  0.5*radius, height, 0, dur+1)]],
    uris[3]: [[(-0.5*radius, -0.5*radius, height, 0, dur+1)]]
}

# simple vertical take_off
def take_off(scf):
    commander = scf.cf.high_level_commander
    commander.takeoff(1,2.0)    # takeoff(height,duration)
    time.sleep(2)

# set Lighting
def light_check(scf):
    scf.cf.param.set_value('led.bitmask', 0)
    scf.cf.param.set_value('ring.effect', 0)

# command every CF to its own Coordinates
def single_go_to_position(scf: SyncCrazyflie, coord):
    # Extract HLCommander of the current CF and send position
    hlcommander = scf.cf.high_level_commander
    uri = scf.cf.link_uri

    for arguments in coord:
        # extract command parameters from drone-coordinate dictionary
        x, y, z  = arguments[0], arguments[1], arguments[2]
        yaw, duration = arguments[3], arguments[4]

        hlcommander.go_to(x, y, z, yaw, duration)
    
    time.sleep(duration)

# spirals every CF except the upper one
def single_turn(scf: SyncCrazyflie):
    hlcommander = scf.cf.high_level_commander
    uri = scf.cf.link_uri
    
    if (uri != uris[0]):            # dinstinction between cf instances
        hlcommander.spiral(
        2*math.pi,                  # angle 360 deg
        radius,                     # initial radius
        radius,                     # final radius
        0,                          # ascend
        2*dur,                      # duration
        False,                      # sideways
        False                       # clockwise
        )
    time.sleep(2*dur)

# lands all CFs at the current position
def land(scf: SyncCrazyflie):
    hlcommander = scf.cf.high_levelcommander
    hlcommander.land(0.0, 2.0)
    time.sleep(2)
    hlcommander.stop()

# taking positions for pyramid pattern
def initial_pos_pyramid(swarm: Swarm):
    swarm.parallel_safe(single_go_to_position, coord_pyr_init)

# taking positions for passing pattern
def initial_pos_passing(swarm: Swarm):
    swarm.parallel_safe(single_go_to_position, coord_pas_first_init)

# runs the pyramid pattern
def pyramid_run(swarm: Swarm):
    swarm.parallel_safe(single_turn)

# runs the passing pattern
def passing_run(swarm: Swarm):
    swarm.parallel_safe(single_go_to_position, coord_pas_first_pas)
    time.sleep(2)
    swarm.parallel_safe(single_go_to_position, coord_pas_second_init)
    time.sleep(1)
    swarm.parallel_safe(single_go_to_position, coord_pas_second_pas)
    time.sleep(1)

# lands all CFs at the specified formation
def land_in_formation(swarm: Swarm):
    swarm.parallel_safe(single_go_to_position, coord_land_formation)
    swarm.parallel_safe(land)

# runs second part of the choreography
def run(swarm: Swarm, uris_param):
    global uris
    uris = uris_param
    
    #print("Takeoff")
    #swarm.sequential(take_off)
    
    print("Pyramid initial positioning")
    initial_pos_pyramid(swarm)
    
    print("Pyramid pattern")
    for i in range(pyr_repetitions):
        pyramid_run(swarm)

    print("Passing initial positioning")
    initial_pos_passing(swarm)
    
    print("Passing pattern")
    passing_run(swarm)

    print("Landing")
    #land_in_formation(swarm)
