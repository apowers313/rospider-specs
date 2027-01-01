# The public camera library with the examined camera, 2026-12-29

A small program was linked with the library 1.1.19 for 64-bit ARM from the public archive of driver 0.2.1001. It opened the camera, chose a picture size, asked for
color, infrared and depth together and counted what came. It set no rate, no exposure and no gain, and it did not switch on lining up, removal of specks or points.

- `320x200.txt`: 20 seconds with the smallest pictures.
- `640x400.txt`: 25 seconds with the largest.
- `infrared-brightness.csv`: the brightness of one infrared picture of the second run. The share of pixels that are 0 is of all pixels; the percentiles leave these out.
- `empty-edges.csv`: how many pixels have a distance in the outer rows and columns of one depth picture of the second run. Only rows and columns on both sides of the border between empty and filled are
  listed, and the outermost ones; all rows and columns farther out are empty. The picture itself is not published, because it shows a home.
- `infrared-dots.csv`: whether single pixels of that infrared picture are brighter than their surroundings, as projected dots would be. Each pixel was divided by the median of the 9 x 9 pixels around it. The
  outermost 20 rows and columns are left out.
- `pixels-without-a-distance.csv`: the share of pixels with the value 0 in that depth picture.
- `start.txt`: the library's lines from the opening of the camera to the first picture in the first run.
- `system.txt`: the system and the kernel of the computer.

The last three lines of the two text files are the time that passed (`real`) and the processor time used (`user` and `sys`): 0.66 of 21.1 seconds and 1.58 of 26.4 seconds.

State of the robot: not moving, only the computer powered, from its own supply. The computer ran another system than the maker's, without ROS. The camera had given its firmware version as 2.0.8 the
day before; it was not read again here.

Looked at by eye, the infrared picture shows floor, walls and furniture clearly and evenly, brightest on the floor just ahead, and no pattern of dots. At most 0.04 percent of its pixels are more than half as bright again as
their surroundings, while 59 to 97 percent of the places have a distance.

What it does not show: why the infrared picture has no dots, and whether it looks the same with the maker's driver; whether the distances equal those of library 1.1.22, and whether the ROS driver of the same archive works. The infrared picture shows another view at another time than
those of 2026-12-28.

Cleaned as CONTRIBUTING.md says.
