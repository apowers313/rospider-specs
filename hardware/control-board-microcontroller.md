<!--
title: Control board microcontroller
description: "Pins, built-in units and debug header of the control board's processor -- for firmware of your own: what each pin leads to, base addresses, clock, free pins, debugger connection."
part: hardware
status: draft
order: 6
group: Boards and buses
-->
# Control board microcontroller

The microcontroller, an STM32F407VET6, runs the robot's [control board](control-board.md): it takes the computer's commands, talks to the
servos, reads the motion sensor and the battery, and serves the buttons, lights, buzzer, display and gamepad. Its program, the
firmware, reaches all of these through the chip's pins and built-in units. You need this page if you write firmware, follow the
[published firmware file](../software/control-board-firmware.md), or trace a signal to the chip. To program the robot you do not need it. Firmware that
sets a pin differently from this page can drive the servo bus the wrong way round or leave the servos without commands.

The connections restate the [maker's schematic](../overview/references.md#maker-schematic), revision V1.0. The use of each pin and unit was read from the
[firmware file that the maker publishes](../overview/references.md#maker-control-board-firmware); the examined board probably runs another version
(inferred). Nobody has connected a debugger to that board or loaded a program into it. Read first: [control board](control-board.md).

<!-- BEGIN GENERATED hazards id=flashing-control-board form=short -->
- HAZARD: Do not write firmware to the control board, not even the file that the maker publishes for the ROSpider. ([full text](control-board.md#firmware-start-up-mode-and-recovery))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

The drawing shows which built-in unit of the chip serves which part of the board, with the pins between them. USART1 and USART6 are serial
ports, ADC1 measures a voltage, and USB OTG HS is the USB host. Note that the servo bus needs two things at once, a serial port and two pins that the program switches itself.

```mermaid
flowchart LR
  link["USB serial chip<br/>to the computer"] <-- "PA9, PA10" --> u1
  subgraph chip [Microcontroller U1]
    u1["USART1 with DMA2"] <--> core["Program"]
    core <--> u6["USART6"]
    core <--> pins["Pins switched and<br/>read by the program"]
    adc["ADC1"] --> core
    core <--> host["USB OTG HS"]
  end
  u6 <-- "PC6, PC7" --> servo["Servo bus buffer"]
  pins -- "PE7, PE8" --> servo
  pins <-- "PB10, PB11" --> i2c["Motion sensor,<br/>display"]
  pins <-- "PE0, PE1, PD9, PA8" --> panel["Buttons, light LED1,<br/>buzzer"]
  battery["Battery divider"] -- "PB0" --> adc
  host <-- "PB14, PB15" --> pad["Gamepad receiver"]
```

## How a servo command passes through the chip

Follow one command from the computer. It arrives as serial bits on pin PA10, where the serial port USART1 turns them into bytes. A
helper unit, DMA2, puts the bytes into memory without work for the processor. The program reads them there and makes a servo command.

All servos share one wire, so the program first claims it: it sets PE7 high, which opens the sending gate of the buffer chip `U2`. Then a second serial port,
USART6, sends the command out of pin PC6. If an answer is expected, the program sets PE7 low and PE8 high. That opens the other gate, and the answer comes back on PC7.
Reports to the computer leave through USART1 on PA9.

This has two consequences for firmware of your own. The two serial ports run at different speeds, 1000000 bit/s to the computer and 115200 bit/s on the
servo bus. And PE7 and PE8 are part of the servo bus: without them no byte reaches a servo and no answer comes back.

How this is known: Hiwonder's schematic, sheets 1 and 2, and Hiwonder's firmware file. The [firmware design](../rebuild/control-board-firmware-design.md) tells the same path with its
times.

## Microcontroller pins in use

To follow any other signal, look up its pin. The table goes circuit by circuit: servo bus, link to the computer, motion sensor and display, second I2C header, gamepad, battery
measurement, buzzer, buttons and lights, debug header, clock and start-up. "Peripheral function" is the use that the published firmware file makes of the pin.

<!-- BEGIN GENERATED table file=data/hardware/mcu-pins.yaml columns=port_pin,signal,connected_to,peripheral,direction -->
| Port and pin | Signal | Connected to | Peripheral function | Direction |
|---|---|---|---|---|
| PC6 | TX | U2 pin 2 | USART6, transmit (Hiwonder's firmware file) | out |
| PC7 | RX | U2 pin 6 | USART6, receive (Hiwonder's firmware file) | in |
| PE7 | TX_CON | U2 pin 1 | plain output (Hiwonder's firmware file) | out |
| PE8 | RX_CON | U2 pin 4 | plain output (Hiwonder's firmware file) | out |
| PA9 | PA9 | U12 pin 20 (its receive input) | USART1, transmit (Hiwonder's firmware file) | out |
| PA10 | PA10 | U12 pin 21 (its transmit output) | USART1, receive (Hiwonder's firmware file) | in |
| PB10 | SCL | U3 pin 13 and P02 pin 4 | plain output, switched by the program as an I2C clock (Hiwonder's firmware file) | out |
| PB11 | SDA | U3 pin 14 and P02 pin 3 | plain input and output, switched by the program as I2C data (Hiwonder's firmware file) | both |
| PB12 | INT2 | U3 pin 9 | EXTI line 12, rising edge (Hiwonder's firmware file) | in |
| PB6 | SCL1 | P01 pin 4 | not set up (Hiwonder's firmware file) | both |
| PB7 | SDA1 | P01 pin 3 | not set up (Hiwonder's firmware file) | both |
| PB14 | D- | USB-1 pin 2 | USB OTG HS, data minus (Hiwonder's firmware file) | both |
| PB15 | D+ | USB-1 pin 3 | USB OTG HS, data plus (Hiwonder's firmware file) | both |
| PB0 | VBAT_DAC | VIN through the divider R27 (100 kohm) and R26 (10 kohm) | ADC1, channel 8 (Hiwonder's firmware file) | in |
| PA8 | BUZZ | Q3 through R32 | plain output, switched by the interrupt of TIM12 (Hiwonder's firmware file) | out |
| PD9 | LED1 | light LED1 | plain output (Hiwonder's firmware file) | out |
| PD10 | LED2 | light LED2 | not set up (Hiwonder's firmware file) | out |
| PD11 | LED3 | light LED3 | not set up (Hiwonder's firmware file) | out |
| PE1 | K1 | button K1 | plain input (Hiwonder's firmware file) | in |
| PE0 | K2 | button K2 | plain input (Hiwonder's firmware file) | in |
| PA13 | SWDIO | J1 pin 3 | debug port of the chip | both |
| PA14 | SWDCLK | J1 pin 4 | debug port of the chip | in |
| PH0 | OSCIN | crystal Y1 | clock input | in |
| PH1 | OSCOUT | crystal Y1 | clock output | out |
| NRST | NRST | button RST, and Q5 through D5 | reset pin | both |
| BOOT0 | BOOT0 | button BOOT, and Q4 through R2 | start mode pin | in |
| PB2 | BOOT1 | ground through R5 (10 kohm) | start mode pin | in |

- **PE7:** High: the board drives the servo bus. By the firmware file PE7 and PE8 are both low while nothing is sent or awaited.
- **PE8:** High: the board listens to the servo bus.
- **PB10:** Pulled up to 3V3 with 1 kohm (R11). Also the clock of the display.
- **PB11:** Pulled up to 3V3 with 1 kohm (R7). Also the data line of the display.
- **PB12:** The motion sensor signals each new reading here.
- **PB6:** Pulled up to 3V3 with 1 kohm (R1). Free for a firmware of your own.
- **PB7:** Pulled up to 3V3 with 1 kohm (R13). Free for a firmware of your own.
- **PB0:** The pin sees one eleventh of the supply voltage behind the power switch.
- **PD10, PD11:** Free for a firmware of your own.
- **PE1:** Pulled up to 3V3 with 10 kohm (R20). The firmware file switches no pull-up of the chip on.
- **PE0:** Pulled up to 3V3 with 10 kohm (R19). The firmware file switches no pull-up of the chip on.
- **NRST:** Pulled up to 3V3 with 10 kohm (R9). The chip can also pull it low itself.
- **BOOT0:** Pulled to ground with 10 kohm (R6). High at a restart: the chip starts its manufacturer's program loader.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

**Free for firmware of your own** are PB6, PB7, PD10 and PD11. PB6 and PB7 lead to the I2C header `P01`, PD10 and PD11 to two lights. Every other pin without a row above has no connection in the drawing and can only
be reached by soldering to the chip. What else a pin can do is in the
[STM32F407 data sheet](../overview/references.md#st-stm32f407-data-sheet).

<details>
<summary>Circuit, chip pin number and active level of the 27 pins</summary>

<!-- BEGIN GENERATED table file=data/hardware/mcu-pins.yaml columns=port_pin,signal,circuit,package_pin,active_level,known_by notes=no -->
| Port and pin | Signal | Circuit | Chip pin number | Active level | Known by |
|---|---|---|---|---|---|
| PC6 | TX | servo-bus | 63 | does not apply | Hiwonder's schematic |
| PC7 | RX | servo-bus | 64 | does not apply | Hiwonder's schematic |
| PE7 | TX_CON | servo-bus | 38 | high (Hiwonder's firmware file) | Hiwonder's schematic |
| PE8 | RX_CON | servo-bus | 39 | high (Hiwonder's firmware file) | Hiwonder's schematic |
| PA9 | PA9 | computer-link | 68 | does not apply | Hiwonder's schematic |
| PA10 | PA10 | computer-link | 69 | does not apply | Hiwonder's schematic |
| PB10 | SCL | imu | 47 | does not apply | Hiwonder's schematic |
| PB11 | SDA | imu | 48 | does not apply | Hiwonder's schematic |
| PB12 | INT2 | imu | 51 | high (Hiwonder's firmware file) | Hiwonder's schematic |
| PB6 | SCL1 | i2c | 92 | does not apply | Hiwonder's schematic |
| PB7 | SDA1 | i2c | 93 | does not apply | Hiwonder's schematic |
| PB14 | D- | usb | 53 | does not apply | Hiwonder's schematic |
| PB15 | D+ | usb | 54 | does not apply | Hiwonder's schematic |
| PB0 | VBAT_DAC | battery-sense | 35 | does not apply | Hiwonder's schematic |
| PA8 | BUZZ | buzzer | 67 | high | Hiwonder's schematic |
| PD9 | LED1 | buttons-and-lights | 56 | low | Hiwonder's schematic |
| PD10 | LED2 | buttons-and-lights | 57 | low | Hiwonder's schematic |
| PD11 | LED3 | buttons-and-lights | 58 | low | Hiwonder's schematic |
| PE1 | K1 | buttons-and-lights | 98 | low | Hiwonder's schematic |
| PE0 | K2 | buttons-and-lights | 97 | low | Hiwonder's schematic |
| PA13 | SWDIO | debug | 72 | does not apply | Hiwonder's schematic |
| PA14 | SWDCLK | debug | 76 | does not apply | Hiwonder's schematic |
| PH0 | OSCIN | clock | 12 | does not apply | Hiwonder's schematic |
| PH1 | OSCOUT | clock | 13 | does not apply | Hiwonder's schematic |
| NRST | NRST | start-up | 14 | low | Hiwonder's schematic |
| BOOT0 | BOOT0 | start-up | 94 | high | Hiwonder's schematic |
| PB2 | BOOT1 | start-up | 37 | does not apply | Hiwonder's schematic |
<!-- END GENERATED -->

</details>

How this is known: Hiwonder's schematic, sheet 1, except where a cell says otherwise.

## Units of the microcontroller in use

Behind the pins work the chip's built-in units: serial ports, timers, converters. A program talks to a unit through its registers. The table says which unit serves what, and at which address its registers
begin. The last two rows serve nothing on this board.

<!-- BEGIN GENERATED table file=data/hardware/peripherals.yaml columns=peripheral,used_for,base_address -->
| Unit | Used for | Base address |
|---|---|---|
| USART1 | control board serial link, 1000000 bit/s, data moved by DMA2 (Hiwonder's firmware file) | 0x40011000 |
| USART6 | servo bus, 115200 bit/s, byte by byte with interrupts (Hiwonder's firmware file) | 0x40011400 |
| ADC1 | Battery voltage: measures the chip's own reference (channel 17), then pin PB0 (channel 8) (Hiwonder's firmware file) | 0x40012000 |
| TIM12 | Tone of the buzzer: counts 100000 steps a second; its interrupt switches pin PA8 (Hiwonder's firmware file) | 0x40001800 |
| TIM14 | Clock of the chip maker's program library (Hiwonder's firmware file) | 0x40002000 |
| USB OTG HS | control board USB host, at full speed (12 Mbit/s) (Hiwonder's firmware file) | 0x40040000 |
| EXTI | Signal of the motion sensor for each new reading, on line 12 (Hiwonder's firmware file) | 0x40013C00 |
| DMA2 | Moves the bytes of USART1 (streams 5 and 7) and the readings of ADC1 (stream 0) to and from memory (Hiwonder's firmware file) | 0x40026400 |
| GPIOA | Pin of the buzzer; pins of USART1 (Hiwonder's firmware file) | 0x40020000 |
| GPIOB | Pins of the I2C bus of motion sensor and display, switched by the program; pins PB0, PB12, PB14 and PB15 (Hiwonder's firmware file) | 0x40020400 |
| GPIOC | Pins of USART6 (Hiwonder's firmware file) | 0x40020800 |
| GPIOD | Pin of the light LED1 (Hiwonder's firmware file) | 0x40020C00 |
| GPIOE | Direction pins of the servo bus; pins of the buttons K1 and K2 (Hiwonder's firmware file) | 0x40021000 |
| USART2 | Nothing on this board. Set up at 9600 bit/s for a Bluetooth module that the board has no socket for (Hiwonder's firmware file) | 0x40004400 |
| UART5 | Nothing on this board. Set up at 100000 bit/s for a radio receiver (SBUS) that the board has no socket for (Hiwonder's firmware file) | 0x40005000 |

- **USART2:** Left over from the maker's other control boards: its pins PD5 and PD6 lead nowhere in the schematic.
- **UART5:** Left over from the maker's other control boards: its pins PC12 and PD2 lead nowhere in the schematic.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

A register's address is the base address plus its offset. For example, the data register of a serial port has the offset 0x04, so that of
USART6, the servo bus, is at 0x40011400 + 0x04 = 0x40011404.

You will not find an I2C unit in the table, although the board has two I2C buses. The firmware file switches PB10 and PB11 as plain pins and
refers to no I2C unit. It also still sets up units for parts that this board does not have, such as a Bluetooth
module (USART2), a radio-control receiver (UART5) and a color screen (SPI2). No pin of them is connected in the drawing, so you can leave them out.

The chip's clock comes from a 16 MHz crystal, `Y1`. The firmware file divides it by 8, multiplies by 168 and divides by 2, which gives the core 168 MHz.

<details>
<summary>Where the chip's reference manual gives each base address</summary>

<!-- BEGIN GENERATED table file=data/hardware/peripherals.yaml columns=peripheral,datasheet_place,known_by notes=no -->
| Unit | Place in the manual | Known by |
|---|---|---|
| USART1 | [st-stm32f407-reference-manual](../overview/references.md#st-stm32f407-reference-manual) table 1, page 66 | part maker's document |
| USART6 | [st-stm32f407-reference-manual](../overview/references.md#st-stm32f407-reference-manual) table 1, page 66 | part maker's document |
| ADC1 | [st-stm32f407-reference-manual](../overview/references.md#st-stm32f407-reference-manual) table 1, page 66 | part maker's document |
| TIM12 | [st-stm32f407-reference-manual](../overview/references.md#st-stm32f407-reference-manual) table 1, page 67 | part maker's document |
| TIM14 | [st-stm32f407-reference-manual](../overview/references.md#st-stm32f407-reference-manual) table 1, page 67 | part maker's document |
| USB OTG HS | [st-stm32f407-reference-manual](../overview/references.md#st-stm32f407-reference-manual) table 1, page 65 | part maker's document |
| EXTI | [st-stm32f407-reference-manual](../overview/references.md#st-stm32f407-reference-manual) table 1, page 66 | part maker's document |
| DMA2 | [st-stm32f407-reference-manual](../overview/references.md#st-stm32f407-reference-manual) table 1, page 65 | part maker's document |
| GPIOA | [st-stm32f407-reference-manual](../overview/references.md#st-stm32f407-reference-manual) table 1, page 65 | part maker's document |
| GPIOB | [st-stm32f407-reference-manual](../overview/references.md#st-stm32f407-reference-manual) table 1, page 65 | part maker's document |
| GPIOC | [st-stm32f407-reference-manual](../overview/references.md#st-stm32f407-reference-manual) table 1, page 65 | part maker's document |
| GPIOD | [st-stm32f407-reference-manual](../overview/references.md#st-stm32f407-reference-manual) table 1, page 65 | part maker's document |
| GPIOE | [st-stm32f407-reference-manual](../overview/references.md#st-stm32f407-reference-manual) table 1, page 65 | part maker's document |
| USART2 | [st-stm32f407-reference-manual](../overview/references.md#st-stm32f407-reference-manual) table 1, page 67 | part maker's document |
| UART5 | [st-stm32f407-reference-manual](../overview/references.md#st-stm32f407-reference-manual) table 1, page 67 | part maker's document |
<!-- END GENERATED -->

</details>

How this is known: the base addresses are in the [STM32F407 reference manual](../overview/references.md#st-stm32f407-reference-manual) table 1 (pages 64 to 67), and its chapters describe the
registers inside each unit. The uses are from Hiwonder's firmware file (clock: address 0x080091A0), the crystal and the missing connections from Hiwonder's schematic, sheet 1.

## Debug access

To watch firmware of your own at work, you need the debug header `J1`. It leads to the serial wire debug connection (SWD) of the ARM processor, the two lines through which a hardware
debugger controls the chip. In the maker's photograph the place has four holes and no header.

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=pin,signal,direction,voltage_mv,goes_to where=connector:control-board-debug-header -->
| Pin | Signal | Direction | Voltage (mV) | Goes to |
|---|---|---|---|---|
| 1 | 3V3 | power-out | 3300 | 3V3 |
| 2 | ground | ground | not recorded | ground |
| 3 | SWDIO | both | 3300 | PA13 |
| 4 | SWDCLK | in | 3300 | PA14 |

- **1:** For the debug probe's level sensing. Do not put 5 V on it: the pin is the supply of the microcontroller and of the motion sensor.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

The microcontroller's supply on pin 1 must never exceed 4.0 V, so a probe that puts 5 V there does not fit. The header has no reset line; the button `RST` does that. Where pin 1 lies is in the
[drawing of the connectors](control-board.md#connectors).

While a debugger holds the program still, nothing commands the servos, so support the robot first (not tried on the robot).

How this is known: Hiwonder's schematic, sheet 1; the limit from the [STM32F407 data sheet](../overview/references.md#st-stm32f407-data-sheet) page 80.

**Next:** [control board firmware design](../rebuild/control-board-firmware-design.md), for what a program for this chip must do, or [computer](computer.md), to go on with the robot's boards. The circuits around the chip
are on [control board](control-board.md#servo-bus-circuit).

## Open questions

No value in the tables is missing, but none of them was checked on the examined board. Before you rely on a pin, follow it with a meter, with the battery out and the data cable pulled.

<!-- BEGIN GENERATED unknowns files=data/hardware/mcu-pins.yaml,data/hardware/peripherals.yaml -->
_No value in the records entered so far is marked unknown._
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-measure): **Debug access:** with the battery out, check each hole against the microcontroller's pins with a meter, and enter how it can be reached in the assembled robot.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code)): src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position (time at bytes 1 and 2, number at byte 3, servos from byte 4)
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))

  <details>
  <summary>46 places cited</summary>

  - sheet 1, buttons BOOT and RST
  - sheet 1, U1 pin 63
  - sheet 2, U2
  - sheet 1, U1 pin 64
  - sheet 1, U1 pin 38
  - sheet 1, U1 pin 39
  - sheet 1, U1 pin 68
  - sheet 1, U12
  - sheet 1, U1 pin 69
  - sheet 1, U1 pin 47
  - sheet 2, U3 and P02
  - sheet 1, U1 pin 48
  - sheet 1, U1 pin 51
  - sheet 2, U3
  - sheet 1, U1 pin 92
  - sheet 2, P01
  - sheet 1, U1 pin 93
  - sheet 1, U1 pin 53
  - sheet 2, USB-1
  - sheet 1, U1 pin 54
  - sheet 1, U1 pin 35
  - sheet 2, R26 and R27
  - sheet 1, U1 pin 67
  - sheet 2, Q3 and BUZ1
  - sheet 1, U1 pin 56
  - sheet 1, LED1
  - sheet 1, U1 pin 57
  - sheet 1, LED2
  - sheet 1, U1 pin 58
  - sheet 1, LED3
  - sheet 1, U1 pin 98
  - sheet 1, K1
  - sheet 1, U1 pin 97
  - sheet 1, K2
  - sheet 1, U1 pin 72
  - sheet 1, J1
  - sheet 1, U1 pin 76
  - sheet 1, U1 pin 12
  - sheet 1, Y1
  - sheet 1, U1 pin 13
  - sheet 1, U1 pin 14
  - sheet 1, RST, Q5 and D5
  - sheet 1, U1 pin 94
  - sheet 1, BOOT, Q4 and R6
  - sheet 1, U1 pin 37
  - sheet 1, R5

  </details>

- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))

  <details>
  <summary>37 places cited</summary>

  - address 0x08008E18 (USART1)
  - address 0x080117DE (move command: time at bytes 2 and 3, number at byte 4, servos from byte 6)
  - address 0x080067F0
  - address 0x08008880
  - address 0x080066CE
  - address 0x0800889A
  - address 0x080088AE
  - address 0x080086F0
  - address 0x08004054
  - address 0x080083DE
  - address 0x08009220
  - address 0x08008884
  - address 0x0800F42E
  - address 0x0800F444
  - address 0x0801400C
  - address 0x0800A268
  - address 0x080088B4
  - address 0x08008E22
  - address 0x080066F8
  - address 0x08008E96
  - address 0x08013FE8
  - address 0x0800838A
  - address 0x080083C4
  - address 0x08008BA4
  - address 0x0800423E
  - address 0x08009294
  - address 0x0800BF70
  - address 0x0800674C
  - address 0x08002A26
  - address 0x08009244
  - address 0x080066E4
  - address 0x080087F8
  - address 0x08006804
  - address 0x0800FB8E
  - address 0x08013FF8
  - address 0x08008E5E
  - address 0x08008DDA

  </details>

- [Sister board v1.1: lessons and source](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t) ([details](../overview/references.md#maker-rrc-v1-1-lesson-sources))
- [STM32F407 data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf) ([details](../overview/references.md#st-stm32f407-data-sheet)): page 80
- [STM32F407 reference manual](https://www.st.com/resource/en/reference_manual/dm00031020-stm32f405-415-stm32f407-417-stm32f427-437-and-stm32f429-439-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32f407-reference-manual))
  - table 1 pages 64 to 67
  - table 1, page 66
  - table 1, page 67
  - table 1, page 65
- [STM32 boot mode note (AN2606)](https://www.st.com/resource/en/application_note/cd00167594-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32-boot-mode-application-note))
- [Reading and writing the Lite board from Linux](https://github.com/hmarthens1/rpi5-ros2-rrclite/blob/4991dc22cedf46aa15f900b19e5c4e4ce6d7d5d1/Lab_02/index.md) ([details](../overview/references.md#hmarthens1-rrc-lite-firmware-lab)): (reading protection; written for a related board)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
