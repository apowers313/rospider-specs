# Hardware

The battery feeds a control board of the maker's own design, and that board drives the 24 servos and supplies the computer. The
servos get the battery's voltage directly; for the computer the board makes 5 V. All servos share one data wire, the servo bus, and
together they carry the robot: when they lose power, it drops. The maker's own parts are the frame, the control board and a small expansion board; most
of the rest can be bought.

The computer is a Jetson Nano. It takes pictures from the depth camera on the arm over USB and distances from the lidar through the expansion
board, which sits on its 40-pin header. It reaches the servos only through the control board, over one USB cable. That
cable also carries power, so the control board can stay under voltage with the power switch off.

The chapter takes the same way. After two pages on the whole robot it follows the current from the battery through the cables, then goes from board
to board, on to the servos and the frame they move, and ends with the sensors. The drawing starts at the battery; thick arrows are power, thin ones data.

```mermaid
flowchart LR
  battery[Battery] ==> switch[Power switch] ==> board[Control board with motion sensor]
  board == "battery voltage" ==> servos[24 servos: legs and arm]
  board -- "servo bus" --> servos
  board == "5 V" ==> computer[Computer]
  computer <-- "USB cable" --> board
  panel[Display and gamepad receiver] <--> board
  lidar[Lidar] --> expansion[Expansion board] --> computer
  camera[Depth camera] -- USB --> computer
  voice[Voice device, in some kits] -- USB --> computer
```

- To charge the robot or find a supply that is missing, read [power](power.md).
- To trace a cable, read [wiring](wiring.md); for the pins of a socket, the page of its board.
- To replace a servo, read [servos](servos.md); to measure or remake a part of the body, [mechanical](mechanical.md).
- To know what a sensor can and cannot see, start at [sensors](sensors.md).
- To find what beeps, lights up or can be pressed, read
  [display, buzzer, lights, buttons and gamepad](display-and-controls.md).

One chip, connector or register is found fastest in the [index from A to Z](../overview/index.md); data sheets are under
[references](../overview/references.md).

<!-- BEGIN GENERATED index part=hardware -->
## Whole robot

- [Specifications](specifications.md) -- The robot's main figures on one page -- size, mass, joints, speed, battery, run time, computer and sensors -- with the maker's stated value beside the value measured on the examined robot.
- [Components](components.md) -- The complete list of the robot's hardware parts -- who makes each, whether it is off the shelf or the maker's own, where it is described -- and which kit contains what.

## Power and wiring

- [Power](power.md) -- Charging, switching on and off, and every supply -- how the current reaches servos and computer, low-battery limits, reading the battery from a program, battery and charger, supply rails, what stays live with the switch off, what is protected, what was measured.
- [Supply of the computer](computer-supply.md) -- How to feed the computer and test its supply -- a wall supply in place of the battery, what the computer draws at rest and under load, what arrives from a wall supply and from the battery, and how the kernel log shows a supply that is too weak.
- [Wiring](wiring.md) -- Every cable of the robot and where its two ends go -- drawing, table of all cables, servo chains, wires, colors, lengths and plugs.

## Boards and buses

- [Control board](control-board.md) -- The board that drives the servos -- its connectors with their pins, chips, power stage, buttons and lights, servo bus circuit, restart and loader, limits, and how it differs from the maker's general board.
- [Control board microcontroller](control-board-microcontroller.md) -- Pins, built-in units and debug header of the control board's processor -- for firmware of your own: what each pin leads to, base addresses, clock, free pins, debugger connection.
- [Computer](computer.md) -- The Jetson Nano module and the carrier board under it -- the 40-pin header, supply input, USB devices, connectors, free ports, chips, power modes, fan and temperatures, recovery mode, storage and identity.
- [Computer under another system](computer-under-another-system.md) -- What a system of your own must set on the computer -- clock limit, memory ranges to leave alone, Wi-Fi power saving, bus numbers, and the temperatures that were seen.
- [Expansion board](expansion-board.md) -- The board on the computer's 40-pin header -- its buttons and lights, its sockets with their pins and the header pin behind each one, rules for wiring to it, and how to recognize it.
- [Display, buzzer, lights, buttons and gamepad](display-and-controls.md) -- What the robot shows, how it beeps, and what each button and stick does -- where each is, what it is wired to, what works from a program and what does nothing.
- [Buses and registers](buses-and-registers.md) -- Every address on every data bus, and the registers in use -- drawing, how a reading crosses the buses, commands to list them, device names, speeds, link settings, base addresses, and what the robot's own software sets.

## Servos and mechanics

- [Servos](servos.md) -- The 24 serial bus servos -- which ID drives which joint, their models, position units, what each reports, what makes one let go, stored limits, and how to replace one.
- [Servos at work](servos-at-work.md) -- How closely the servos follow their targets, and how warm they get -- the delay, the distance that stays at rest and under the robot's weight, and the temperatures in standing and walking.
- [Mechanical](mechanical.md) -- The robot's body, legs and arm -- joint axes and limits, link lengths, masses, sensor positions, sizes of the parts, fasteners -- and how the maker's robot model compares with the examined robot.

## Sensors

- [Sensors](sensors.md) -- Every sensor on the robot, also those inside other parts -- what each one measures, where it sits, how its reading reaches a program, and what the robot cannot sense.
- [Lidar](lidar.md) -- The scanner that measures distances all around the robot in one plane -- its model, position and scan direction, plug and supply, specified and measured performance, and the filters the robot applies.
- [Depth camera](depth-camera.md) -- The color and depth camera on the arm -- its model, how its position follows the arm, its picture streams, lens calibration, specified and measured performance, and the settings it is started with.
- [IMU](imu.md) -- The inertial sensor that measures turning and acceleration -- how a reading reaches your program, which way its axes point, how far to trust it, how it is set up, and how to calibrate it.
- [Sound](sound.md) -- The microphones and loudspeakers of the kits -- which kit has which device, how each connects, what sound a program can get from it, and how it is set up.
<!-- END GENERATED -->
