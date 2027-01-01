# Evidence

Cleaned captures from the examined robot that the facts in `data/` point at: command output, measurement notes, and
tables and summaries worked out from recordings. They were taken from 2026-12-28 to 2026-12-31, some under the maker's system and some under another.

"Another system than the maker's" in a capture means that the computer ran a newer Linux from a second memory card, without any of the maker's
programs. Such a capture shows what the robot's parts do, and nothing about what the maker's programs do;
[as examined](../overview/as-examined.md#readings-under-another-system) explains the difference.

One folder per capture, newest first. Some captures cover more than one day, and their own pages say which:

- [2026-12-31, walking on two floors](2026-12-31-walking-on-two-floors/README.md): how far the robot came of the way it was ordered to go, on tiles and on
  carpet, with its change of heading and the tilt of the body, on its battery, driven by another walking program than the maker's.
- [2026-12-31, servos under weight](2026-12-31-servos-under-weight/README.md): how the servos hold, follow and warm while the robot stands and walks on tiles and on
  carpet, how much of an ordered step the legs make, how closely the arm reaches its poses, and the supply voltage that the servos report.
- [2026-12-31, servo limits](2026-12-31-servo-limits/README.md): what servos 21 to 24 of the arm did when they were ordered past the limits stored in
  them, and limp joints that lay outside their range, with the robot lying or on a box, on its battery, and another system than the maker's running.
- [2026-12-31, motion sensor, tilts and turns](2026-12-31-motion-sensor-tilts-and-turns/README.md): the motion sensor while the robot tilted its body with its own legs, and the turn of
  every recorded walk by the motion sensor and by the lidar, on the battery.
- [2026-12-31, motion sensor, fastest turning](2026-12-31-motion-sensor-fastest-turning/README.md): the largest turning rates in about 54 minutes of
  recordings of 2026-12-30 and 2026-12-31, by what the robot did, on its battery: at most 45 degrees per second by its own legs, 59 while a person picked it up.
- [2026-12-31, turns of the lidar and the robot in its view](2026-12-31-lidar-turns-and-own-body/README.md): how evenly the lidar turns, in which directions it sees the robot itself, how far such hits lie from the middle lines of the legs, and walks measured by the lidar beside the motion sensor, on 2026-12-30 and 2026-12-31, with the robot on its battery.
- [2026-12-31, hip joint signs](2026-12-31-hip-joint-signs/README.md): six walks with the way ordered and the way measured by lidar, and the positions of the
  hip and upper leg servos during one of them, with the robot on tiles on its battery.
- [2026-12-31, folded posture](2026-12-31-folded-posture-joints/README.md): the joint positions before and after all servos were released with the robot
  on its belly, the way down, the folded arm while the robot walked, and the lowest and highest position of every servo in use.
- [2026-12-31, temperatures of the computer](2026-12-31-computer-temperatures/README.md): four readings of the sensors in the processor chip with little to do and with moderate work, under another system than the maker's, with the computer on wall power.
- [2026-12-31, computer radio in two networks](2026-12-31-computer-radio-two-networks/README.md): under another system than the maker's, the radio as a
  client of one network and an access point of its own at the same time, and as an access point alone; computer on a wall supply, servos without supply.
- [2026-12-31, camera opened again and again](2026-12-31-camera-reopened/README.md): one program opens the camera 14 times in half an hour, five times after a loss on USB, and the library looks 18 times for a
  camera that came back. On battery, under another system than the maker's.
- [2026-12-31, camera lost on USB](2026-12-31-camera-lost-on-usb/README.md): all 23 times the depth camera left the USB bus on that day, what its library wrote at one of them, the times of its messages at four more, and what the
  robot did around eleven of them, with the robot on its battery and another system than the maker's running.
- [2026-12-31, arm joint ranges](2026-12-31-arm-joint-ranges/README.md): how far the joints of the arm and the empty gripper turned under their own
  motors, and where the joints lay with no servo holding, with the robot lying or standing on its battery.
- [2026-12-30, device rule](2026-12-30-system-device-rule/README.md): a program that could open the depth camera directly after a new udev rule was put
  into force, without a restart, under another system than the maker's.
- [2026-12-30, start from another card](2026-12-30-start-from-another-card/README.md): the computer started from a second memory card that holds no
  start-up partitions, no kernel and no `extlinux.conf`, and the devices that worked under that card's system, Ubuntu 26.04 with the kernels 7.2.11 and 7.3.11.
- [2026-12-30, servos following in the air](2026-12-30-servos-following-in-the-air/README.md): how late and how exactly the servos follow their commands, how fast
  the leg servos turn, how servo 19 warms, how warm all servos are after a rest, and what supply voltage they report beside the control board, with the robot on a box and its feet in the air.
- [2026-12-30, servos holding](2026-12-30-servo-holding/README.md): what all 24 servos reported after the robot was switched on, how they took hold and how
  they let go, with the robot on a box, on its battery, and another system than the maker's running.
- [2026-12-30, on the battery](2026-12-30-power-on-battery/README.md): the battery's voltage after a charge, over two sessions of about an hour and while the
  robot walked, and the computer's 5 V input second by second. Another system than the maker's was running.
- [2026-12-30, power, computer without the battery](2026-12-30-power-computer-without-battery/README.md): pictures of the depth camera and
  scans of the lidar over an hour with the main switch off, and three single readings of the computer's 5 V input on the next day, under another system than the maker's.
- [2026-12-30, power after the servos let go](2026-12-30-power-after-servos-let-go/README.md): the battery's voltage before and after
  25 moments at which the servos let go, and during a session on a box with the feet in the air, under another system than the maker's.
- [2026-12-30, motion sensor, rate](2026-12-30-motion-sensor-rate/README.md): how many motion packets the control board sent a second and how evenly they came, at rest and while walking, on the battery;
  and the offsets in the first 19 minutes after a start.
- [2026-12-30, motion sensor at rest](2026-12-30-motion-sensor-at-rest/README.md): turning rate and acceleration while the robot did not move, after three starts on the battery on 2026-12-30 and
  2026-12-31, and how far a heading made from them drifted.
- [2026-12-30, raw bytes of the lidar](2026-12-30-lidar-raw-bytes/README.md): what the lidar sends over its serial line, read without a driver in 10 seconds at rest: one packet, the counts, the scatter, the readings of more than 12 m, and the near readings by direction. The computer ran on a wall supply of its own.
- [2026-12-30, leg joints standing alike](2026-12-30-leg-joints-standing-alike/README.md): the angles that the 18 leg servos reported while all six legs held the
  standing pose, with the robot on a box and its feet in the air, and what the owner saw.
- [2026-12-30, leg joint ranges](2026-12-30-leg-joint-ranges/README.md): the lowest and highest position that each leg servo reported while its joint was
  turned by hand and by its own motor, with the robot on a box and its feet in the air.
- [2026-12-30, packets and times of the control board](2026-12-30-control-board-timing/README.md): packets on the control board's serial line byte for byte, how long its answers take, how often its battery and gamepad
  reports come, 100 openings of the port, missed answers and faults of the line, with the robot on its battery and another program than the maker's at the port.
- [2026-12-30, control board after K2](2026-12-30-control-board-after-k2/README.md): what the control board still answered while it moved the legs by itself after
  button `K2` was held, how far each joint moved and where it came to rest, the beat, the battery voltage, and all joints before and after a short press of `K1`,
  with the robot on a box.
- [2026-12-30, the computer's radio, card slot and power monitor](2026-12-30-computer-radio-slot-and-power-monitor/README.md): the Wi-Fi link and its delay with power saving on and off, a second card in the computer's own slot, and the I2C controller of the power monitor, with another system than the maker's and the computer on wall power.
- [2026-12-30, computer: identity memories](2026-12-30-computer-identity-memories/README.md): two small memories that answered at 0x50 and 0x57 on the computer's I2C bus 2.
- [2026-12-30, camera rates](2026-12-30-camera-rates/README.md): how many pictures a second the camera gave for an hour and beside four busy programs, and the library's answer when none came in time, under another
  system than the maker's.
- [2026-12-30, camera library in a program of its own](2026-12-30-camera-library/README.md): starts, a newer kernel, the sockets that the library 1.1.19 needs, and the share of pixels without a distance
  in a still view, with only the computer powered and under another system than the maker's.
- [2026-12-30, button K2](2026-12-30-button-k2/README.md): the angles of the leg joints before and after button `K2` of the control board was
  held for about 2 seconds, with the robot on a box.
- [2026-12-30, arm servos released](2026-12-30-arm-servos-released/README.md): how the folded arm settled in twelve releases of its servos, with the robot
  lying, on its battery, and another system than the maker's running.
- [2026-12-29, system load and graphics](2026-12-29-system-load-and-graphics/README.md): what the maker's programs use of processor and memory while the robot is idle, what the container costs, which programs still ran 20 hours after the start, and a small CUDA program on the computer and in containers, with the computer on a supply of its own and the servos without power.
- [2026-12-29, start-up settings](2026-12-29-start-up-settings/README.md): the options the kernel was started with, and the
  settings file and kernel files in each of the computer's two memories.
- [2026-12-29, start-up code](2026-12-29-start-up-code/README.md): the version and some built-in settings of U-Boot, the last start-up program, read from
  two partitions of the built-in memory.
- [2026-12-29, the computer's 5 V input](2026-12-29-power-computer-input/README.md): voltage and current at the computer on a wall supply, at rest and under
  load, under the maker's system and under another one, and who may read the computer's power monitor.
- [2026-12-29, maker's system after restarts](2026-12-29-makers-system-after-restarts/README.md): the time to the first login in eleven starts, which
  messages are left from before a restart, the maker's programs beside a silent control board, who holds the board's port after the stop, and the names of
  the partitions, with the computer on a supply of its own and the servos without power.
- [2026-12-29, control board on USB power](2026-12-29-control-board-on-usb-power/README.md): what came from the control board, to 2026-12-31, while the power switch was off and the board had power only through its data cable: first its battery value, then nothing.
- [2026-12-29, computer QSPI controller](2026-12-29-computer-qspi-controller/README.md): what another system than the maker's printed when it
  looked for a start-up flash chip on the computer's QSPI controller, at four starts up to 2026-12-31, and that the maker's system has no device file for such a chip.
- [2026-12-29, computer: fan, load and restarts](2026-12-29-computer-fan-load-and-restarts/README.md): the speed of the computer's fan, temperatures and power under full load, the reading speed of the memory card, the card slot's detect pin and supplies, and what the kernel prints about the cause of a restart.
- [2026-12-29, the computer's clock and memory](2026-12-29-computer-clock-and-memory/README.md): the highest clock of the processor under two systems, one packing job that failed with damaged data under another system than the maker's, and the ranges of the working memory that are set aside, with the computer on wall power and the servos without supply.
- [2026-12-29, computer and container](2026-12-29-computer-and-container/README.md): what the computer and its
  ROS 2 container reported, with the computer on wall power, the control board alive over USB only, and nothing
  driving the servos. Readings that depend on battery power (servo states, the motion sensor, the battery voltage) are
  not what a robot on its battery reports.
- [2026-12-29, camera with the public library](2026-12-29-camera-public-library/README.md): picture rates, processor time, the brightness of one infrared picture and the empty edges of one depth picture, read with
  library 1.1.19 by a small program without ROS, under another system than the maker's.
- [2026-12-29, camera library on newer Ubuntu](2026-12-29-camera-library-on-newer-ubuntu/README.md): the robot's camera library 1.1.22 loaded in containers of Ubuntu 24.04 and 26.04,
  under the maker's system. No picture was taken.
- [2026-12-29, camera driver load](2026-12-29-camera-driver-load/README.md): the processor time that the camera driver and the maker's other
  programs had used in 19 hours, with the computer on its own supply and nothing driving the servos.
- [2026-12-29, another kernel by kexec](2026-12-29-another-kernel-by-kexec/README.md): what the maker's kernel offers for a handover to another kernel,
  and the messages of a 7.2.11 kernel at the places where it stopped.
- [2026-12-28, walks](2026-12-28-walks/README.md): what the walking program sent to the leg servos while the robot walked on
  the floor on its battery.
- [2026-12-28, body and camera while walking](2026-12-28-walking-body-and-camera/README.md): how the body surges and tilts and how far the camera picture
  jumps in the maker's tripod walk, on the floor on its battery.
- [2026-12-28, storage backup](2026-12-28-storage-backup/README.md): how both of the computer's memories were copied whole over the network and how the copies were checked, and what the kernel said about their file systems at the start before, with the computer alone on a power bank and the servos without power.
- [2026-12-28, servo readings](2026-12-28-servo-readings/README.md): position, stored offset, temperature, voltage and holding state of all 24 servos after a
  walk, with the robot standing on its battery and its programs stopped.
- [2026-12-28, over-current alarms](2026-12-28-power-over-current-alarms/README.md): how often the computer's kernel logged `OC ALARM` on two outside
  supplies, a wall outlet and a power bank, with the maker's programs running and stopped.
- [2026-12-28, start of the camera](2026-12-28-camera-start/README.md): how long the maker's camera driver took to its first picture at three starts, and the counters that the
  camera reports when it is opened, on battery, with the maker's programs running.
- [2026-12-28, camera pictures](2026-12-28-camera-pictures/README.md): tables worked out from the recorded pictures of two walks: where distances are
  missing, how they compare with the lidar, how color and depth line up, and how bright the infrared picture is.
- [2026-12-28, camera lost on USB](2026-12-28-camera-lost-on-usb/README.md): what the maker's camera driver wrote when the camera left the USB bus
  twice and came back, with the robot on its battery and not walking.

Evidence written as `pending:` in a data file is not here yet, and `robot:` names a file on the robot that is not published;
[conventions](../overview/conventions.md#evidence-pointers) explains every kind of pointer.

The first lines of each file name the command that made it, the date and the state of the robot. A capture is never
edited afterwards. How to add one is in [CONTRIBUTING](../CONTRIBUTING.md#adding-evidence).
