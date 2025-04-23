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
Testing type compatibility of API with dictionaries
"""

radius = 1.0
height = 2
yaw_square = 3
a = [1,2]

coord_square_init = [
    [(          radius,                   radius,             height,     yaw_square,            2,         False),(          radius*2,                   radius,             height,     yaw_square,            2,         True)],
    [(          radius,                  -radius,             height,     yaw_square,            2,         False),(          5,                   3,             7,     yaw_square,            2,         True)],
]

coord_square_init2 = [
    [          radius,                   radius,             height,     yaw_square,            2,         False],
    [          radius,                  -radius,             height,     yaw_square,            2,         False],
    [         -radius,                   radius,             height,     yaw_square,            2,         False],
    [         -radius,                  -radius,             height,     yaw_square,            2,         False]
]

test = [[(          radius,                   radius,             height,     yaw_square,            2,         False)],[()]]

def to_dict4(coordinates : list):
    """
    This function is used, because the individual drones each need a list with points connected with their uri to be individually 
    flown by the HighLevelCommander
    """

    pos = {
        a[0]:coordinates[0],
        a[1]:coordinates[1],
        #uris[2]:[coordinates[2]],
        #uris[3]:[coordinates[3]]
    }
    return pos

c = to_dict4(test)
print(c)

for i in range (0,len(c),1):
    print(i)
    if len(c[i+1][0]) != 0:
        print(len(c[1][i]))

        print(c[1])

        print(c[1][0])

        print(c[1][0][0])
        
    else:
        print("leer")
    

c = c[1]
print(c[0])

for arguments in c:

    # reassign variables
    x, y, z  = arguments[0], arguments[1], arguments[2]
    duration = arguments[3]

    # print to console
    print('Setting position {},{},{},{}'.format(x, y, z, duration))


# reassign variables
xa, ya, za  = c[0][0], c[0][1], c[0][2]
durationa = c[0][3]

# print to console
print('### Setting position2 {},{},{},{}'.format(xa, ya, za, durationa))


colors = [
    (20, 20, 20),       # white
    (20, 20, 21),       # white
    (20, 20, 22),       # white
    (20, 13, 0)        # orange
]


print(colors[0])

colors = {
   "orange": (20, 21, 22),       # white
    
}

rgb = colors["orange"]
print(rgb)

r,g,b = rgb[0], rgb[1], rgb[2]
print(r)
print(g)
print(b)
