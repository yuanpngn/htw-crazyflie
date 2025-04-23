# Installation steps on ubuntu

## Prerequisits

sudo apt install git pip # install package manager and git  
sudo apt install software-properties-common # add old python repos to package list  
sudo apt update && sudo apt upgrade # update package list  
sudo apt install python3.7 # install old python version

## Client

pip install crazyflie-lib-python OR in /htw-crazyflie/lib/crazyflie-lib-python/ pip install -e . # install library  
pip install cfclient # install client software from archive

## USB dialout rights

This needs to be done, when the user is not a member of the group that has access to the usb dialout:  
sudo usermod -aG dialout $USERNAME  
sudo nano /etc/udev/rules.d/99-crazyflie.rules  
--> add line: SUBSYSTEM=="usb", ATTR{idVendor}=="1915", ATTR{idProduct}=="7777", MODE="0666"
