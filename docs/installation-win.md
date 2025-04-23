# Installation on Windows (10 or higher)

These instructions are not recommended. Due to lack of time and the amount of troubles, the
usage on windows couldn't be neither achieved, nor be tested. As a result the following
may not be complete, or not working at all.

## Install the project

1.  Install Python 3.7.9 32-bit (on PATH) as main installation or virtual environment
1.  Clone the repo with submodules (git clone --recurse !!!)

## Run the cfclient

1. Go to /lib/crazyflie-lib-python and run "pip install -e ."
1. Go to /lib/crazyflie-clients-python and run "pip install -e ."
1. If not yet installed with that run "pip install libusb" for radio drivers
1. Run with "cfclient"

## Run the project

1. Run the cfclient
1. Go to /src/single_flight/ and run a pattern script with "python filename.py"
