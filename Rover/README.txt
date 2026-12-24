Code for the Whiteboard Rover project.

Hardware stack:
- Top: Adafruit ESP-S3 Reverse board, with color display on the underside (https://www.adafruit.com/product/5691)
- L3:  9 degree of freedom IMU (https://www.adafruit.com/product/4565)
- L2:
- L1:

To update code on the board:
- Connect USB-C from laptop to the connector on the top board (not to the battery pack)
- Copy modified files to /Volumes/CIRCUITPY

To connect a terminal to the board:
- Find the device name: ls -l /dev/cu.usbmodem*
- Connect with screen: screen /dev/cu.usbmodem8B8F265D28041, then wait, then <enter>
- Detatch with Ctrl-A d

Wires to enable/disable the lidar sensors
- D6 (red)
- D5 (brown)
