# Installations on the bitcraze vm to work

These steps are the ones used, to achieve a working bitcraze vm on a windows system

## Steps

1. Install the VirutalBox environment including the guest additions
1. Download the Bitcraze VM, configure it with a little more RAM and CPU than preconfigured
1. Start up the VM, log in with user "bitcraze" and password "crazyflie" (keep in mind the keyboard layout)
1. Change the keyboard layout to your preferred one with sudo nano /etc/default/keyboard (Enter), change XKBLAYOUT
1. Install a generic USB driver on your windows host machine, like Zadig
1. Insert a Crazyradio on a usb slot, allow passthrough in vm via Devices > USB > Settings > add USB > Crazyradio
1. Run the updatescript for the preinstalled bitcraze repos on the desktop
1. If a libxcb error or something similar occurs, install the missing libxcb dependency via another package (e.g. via sudo apt install xcb)
