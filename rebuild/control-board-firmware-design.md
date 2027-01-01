<!--
title: Control board firmware design
description: "Write the control board's program anew -- start-up, clocks, pins, tasks, serial link, servo bus with every subcommand, hobby servo replies and failures, step by step, with tests."
part: rebuild
status: draft
order: 20
group: Control board firmware
-->
# Control board firmware design

The firmware is the program inside the control board. It turns the computer's packets, short messages of bytes, into commands for the servos, and it reports
battery, motion sensor, buttons and gamepad back to the computer. Everything that moves depends on it, because no servo is wired to the computer. It stands between
the [board driver](board-driver-program.md) (`/ros_robot_controller`) on the computer and the 24 servos. You can take a finished real-time kernel, USB library and display library; you write
the rest, about ten short jobs. Remember one consequence: the published firmware knows nothing of walking, stores nothing, and never stops the robot by itself.

This page rests on the firmware file that the maker publishes, read by examining its machine code, and on what the examined board did and answered from 2026-12-28 to 2026-12-31. Nothing here was tried by loading a
program on a board. The examined board probably holds another version than the file, so each difference that is known is named.

Read first: [control board serial protocol](../api/control-board-serial-protocol.md) and [servo bus protocol](../api/servo-bus-protocol.md), which give every packet. This page gives what happens between them. The jobs for
the motion sensor, the battery, light, buzzer, buttons, display and gamepad have [a page of their own](control-board-firmware-devices.md).

Load your program only into a board that you made, and with no servo connected; the steps are on [from parts to a walking robot](commissioning.md#2-write-the-firmware). A finished robot keeps the program it has:

<!-- BEGIN GENERATED hazards id=flashing-control-board form=short -->
- HAZARD: Do not write firmware to the control board, not even the file that the maker publishes for the ROSpider. ([full text](../hardware/control-board.md#firmware-start-up-mode-and-recovery))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

The drawing shows the jobs inside the firmware and what flows between them. Note that only one job, the command task, uses the servo bus, and that everything for the computer passes one queue.

```mermaid
flowchart TB
  PC[Computer] -->|packets| DO[Command task]
  DO -->|moves, reads| SERVO[24 servos]
  DO -->|patterns| LB[Light and buzzer timers]
  DO -->|text| OLED[Display task]
  DO -->|replies| Q[Send queue]
  TIM[Battery and button timers] -->|reports| Q
  IMU[Motion sensor task] -->|reports| Q
  PAD[USB host for the gamepad] -->|reports| Q
  Q --> PC2[Computer]
```

## How it works: one move command

Follow one packet, `AA 55 05 0A 01 F4 01 02 01 F4 01 02 B0 04 44`. It says: within 500 ms, move servo 1 to position 500 and servo 2 to position 1200. Function `05` is the servo bus, the one wire that all servos share, and subcommand `01`, the first byte of the
content, is a move. Positions are counted from 0 to 1000, so the second one is too high.

The bytes arrive at 1000000 bit/s. A helper unit of the chip, the DMA, puts them into a small ring, a store that is filled from the beginning again when it is full. It needs no help from the
processor. When the line falls quiet, or the ring is half or completely full, an interrupt follows, a signal that makes the processor leave its work for a moment. The processor then copies the new bytes into a buffer of 2048 bytes and wakes the command task.

The command task takes the bytes one by one through six states: first start byte, second start byte, function, length, payload (the content), checksum. When the checksum fits, it calls the job for that function.

For a move, the job limits the first position to 1000 and builds the servo's own packet of 10 bytes, `55 55 01 07 01 F4 01 F4 01 0C`. It switches the bus driver, the chip in front of the wire, to sending. Then it sleeps while an interrupt sends byte after byte.
When the last has left, 0.87 ms later, the task wakes and does the same for servo 2, whose packet now says 1000. No answer goes to the computer.

This has three consequences:

- **Servos named in one packet start one after another**, the last of 24 about 20 ms after the first.
- **While the task works, other commands wait.** Reports keep flowing, because other tasks make them.
- **Nothing measures the time since the last command.** So the servos keep their last order when the computer falls silent.

How this is known: the maker's firmware file, at the addresses that the sections below give. The bytes and the times are worked out.

## Which behavior a copy needs

The packet above already asks for a decision, because the published file and the examined board look for its numbers in different places. The rule is: **take the packet layouts from the examined board, and everything else from the published file.**
The robot's own programs send the layouts that the examined board obeys. The file reads two of them wrongly, so a board that follows the file there would send servos to wrong positions.

The table goes through the points where the two differ. Bytes are counted from 0 at the start of the payload.

| Point | Published file | Examined board | Make this |
|---|---|---|---|
| Move command (function 0x05, subcommand 0x01) | time at payload bytes 2 and 3, number of servos at 4, then 4 bytes per servo from byte 6 | time at 1 and 2, number at 3, then 3 bytes per servo from byte 4 | the examined board's |
| Light command (0x01) | times at bytes 2, 4 and 6 | not tried; the maker's library sends them at 1, 3 and 5 | the library's |
| Function 0x04 (hobby servos) | ignored | answers reads: position 1500, offset 0 | [as below](#hobby-servo-numbers) |
| Button `K2` held for about 2 seconds | reported, nothing else | reported, and then the legs moved for about 7 seconds, most likely by the board's own order ([what was seen](../software/control-board-firmware.md#what-the-board-does-by-itself)) | the file's: a report and no motion |
| All other packets, texts, times, pitches and limits | as described here | the reports, all nine servo reads, release and hold of a servo, and the status for a silent servo agree; the buzzer sounds on its packet (reported by the robot's owner), its pitch and times were not measured; the display and the rest were not tried | the file's |

The two wrong layouts have one simple cause (inferred): the file's program rounds the place of each two-byte number up to an even byte, while the packet has no gaps. If you write in C, mark every packet structure as packed, or read numbers byte by byte.

How this is known: the maker's firmware file (addresses 0x080117DE to 0x080117F8 for moves, 0x0801149E to 0x080114A2 for the light, 0x080113C0 for the functions it carries out); the examined board's answers, measured on 2026-12-28; that the robot walks on the library's packets.
On the examined board, [button `K2`](../evidence/2026-12-30-control-board-after-k2/README.md) and [release and hold](../evidence/2026-12-30-servo-holding/README.md) were measured on 2026-12-30 with [another program than the maker's](../overview/as-examined.md#readings-under-another-system). `K2` was held once, and that the board ordered the motion is inferred.

## What you need

To build a program with this behavior you need the parts below, and none of the software comes from the maker. The maker's own program is built the same way, but which editions it uses is not known.

| Part | Used for | Remarks |
|---|---|---|
| [Control board](control-board-circuit.md) that you made | the target | microcontroller STM32F407VET6, crystal 16 MHz |
| A compiler for the Cortex-M4 with hardware floating point | building | any |
| FreeRTOS, or any real-time kernel (a small system that lets several jobs take turns) with priorities, queues and 1 ms ticks | tasks | a program with one loop can do the same work, but check the [gaps between reports](#check-your-copy) |
| A USB host library with the HID class (keyboards, gamepads and the like), for example the chip maker's | the gamepad's receiver | only the [report format](control-board-firmware-devices.md#gamepad) is special |
| [U8g2](../overview/references.md#olikraus-u8g2-source) with its font `u8g2_font_synchronizer_nbp_tf` | the display | the look is the maker's choice; any 7-dot font works |
| A debug probe on header `J1` | loading | keeps the serial line free; the [USB cable](commissioning.md#2-write-the-firmware) can load too |

You also need two documents. The registers of the chip, its numbered setting places, are in the [STM32F407 reference manual](../overview/references.md#st-stm32f407-reference-manual), and those of the motion sensor in the [QMI8658A data sheet](../overview/references.md#qst-qmi8658a-data-sheet).

The linker, the tool that gives your program its places in memory, needs the chip's memory:

| Memory | Address | Size | Use |
|---|---|---|---|
| Flash | 0x08000000 | 512 KB | program; vectors first |
| Main RAM | 0x20000000 | 128 KB | everything; the published file starts its stack at 0x20017F78 |
| Core-coupled RAM | 0x10000000 | 64 KB | stacks and variables only |

Keep every buffer that the DMA reads or fills in the main RAM, because the DMA cannot reach the other one. A packet put there never leaves the board.

How this is known: [STM32F407 reference manual](../overview/references.md#st-stm32f407-reference-manual) section 2.3.1 and [STM32F407 data sheet](../overview/references.md#st-stm32f407-data-sheet) section 8, the E in the part number for 512 KB; the stack from the first word of the maker's firmware file.

## Start

At power-on the program first sets up the chip, then the tasks take over. The board must be ready before the computer opens the line, but no order is watched from outside. The published file does the following.

1. Start the [clocks](#clocks). If the crystal does not start within 100 ms, or fails later, the program stops for good.
2. Set the [pins](#pins). From this moment `LED1` is lit.
3. Set up serial ports, timers and the analog converter, which measures voltages ([units](#units-of-the-chip)). All interrupts in use get priority 5.
4. Prepare the receive buffer, set both wires of the sensor bus high, then create all tasks and start the kernel. From now on [their priority](#tasks-and-their-order) decides who runs first.
5. The motion sensor task resets and sets up the sensor (0.12 s and more). Its first report follows.
6. The main task sets up servo bus, light, buzzer and buttons, starts the timers, and enters the four command functions. It sends nothing to a servo and makes no sound.
7. The display shows its two lines of `---.---.---.---` as soon as the processor has time for it. The battery line follows one to two seconds after power-on, with the first battery report at 1.05 s.

Keep the silence of step 6 in a copy. Because the start sends no servo command, servos that hold go on holding when the board alone restarts.

### Clocks

The times and speeds on this page are derived from the crystal of 16 MHz. The settings are:

| Clock | How it is made | Result |
|---|---|---|
| Core | crystal divided by 8, times 168, divided by 2 | 168 MHz |
| USB | crystal divided by 8, times 168, divided by 7 | 48 MHz |
| Bus AHB | the core clock | 168 MHz |
| Bus APB1 | from the core clock; its timers run at 84 MHz | 42 MHz |
| Bus APB2 | from the core clock | 84 MHz |

The chip's voltage scale is 1. Flash memory runs with 5 wait states, with prefetch and both caches on. The chip's clock watch (CSS) is on.

### Pins

The pins join the program to the board's [circuits](control-board-circuit.md). A pull-up or pull-down is a resistor that holds an idle wire high or low. Where the column for the start is empty, there is no level to set.

| Pin | Set to | Level at start | Purpose |
|---|---|---|---|
| PA9, PA10 | USART1 (function 7), no pull | | computer, send and receive |
| PC6, PC7 | USART6 (function 8), the chip's pull-up on both | | servo bus, send and receive |
| PE7 | output, push-pull, no pull | low | high: the board drives the servo bus |
| PE8 | output, push-pull, no pull | low | high: the board listens to the servo bus |
| PB10 | output, push-pull, no pull | high | clock of the sensor and display bus |
| PB11 | output, push-pull, no pull; input with pull-up while reading | high | data of that bus |
| PB12 | input with pull-down, interrupt on the rising edge | | the sensor's "new reading" |
| PB0 | analog | | battery |
| PA8 | output, pull-down | low | buzzer |
| PD9 | output, push-pull, no pull | low, so `LED1` is on | light, low is on |
| PE1, PE0 | input without pull | | buttons K1 and K2, low is pressed; 10 kiloohm on the board pull them up |
| PB14, PB15 | USB OTG HS (function 12), no pull | | gamepad's receiver, host at 12 Mbit/s |

The number of each pin on the chip, its net and its other end stand in the [pin table](../hardware/control-board-microcontroller.md#microcontroller-pins-in-use). The two tables together give all that a header file for the pins needs.

PE7 and PE8 matter most, because without them no byte reaches a servo and no answer comes back. The sensor bus is switched by the program, so PB10 and PB11 need no function number.

`LED2` (PD10) and `LED3` (PD11) stay dark, because the file never sets their pins up. It makes most unused pins analog inputs without a pull; nothing on this board depends on that.

The chip offers four output speeds. The file gives PA9, PA10, PC6, PC7, PE7, PE8, PB10, PB11, PB14 and PB15 the highest, PD9 the second and PA8 the lowest. Only PB14 and PB15 need a high one;
on the others a slower one makes softer edges and changes nothing else at these bit rates (inferred).

### Units of the chip

Behind the pins work units of the chip, and each needs its own settings. USART1 and USART6 are serial ports, ADC1 is the analog converter, TIM12 is the timer that makes the buzzer's tone, and USB OTG HS is the USB unit.

| Chip unit | Setting |
|---|---|
| USART1 | 1000000 bit/s, 8 data bits, no parity, 1 stop bit; receiving by DMA2 stream 5, channel 4, in an endless ring of 256 bytes; sending by DMA2 stream 7, channel 4 |
| USART6 | 115200 bit/s, 8 data bits, no parity, 1 stop bit; an interrupt for each byte |
| ADC1 | clock 84 MHz divided by 8; 12 bits; the chip's reference (channel 17) first, then PB0 (channel 8), 480 clock steps each; results by DMA2 stream 0 |
| TIM12 | 84 MHz divided by 840, so 100000 steps a second |
| USB OTG HS | host, the chip's inner full-speed driver, 12 channels, no DMA; sensing of the supply (VBUS) off, and its pin is not set up; receive buffer 512 words, send buffers 256 and 224 words. Low-speed devices are served too |

The file also sets up a radio receiver on UART5, a Bluetooth module on USART2, a display bus on SPI2 and motor timers. The schematic has no net for them, so leave them out. Its start text `Start...` goes only to a debug probe on `J1`, so leave that out too. It writes no option bytes (the chip's own start settings) and no flash memory, and it starts no watchdog, the counter that restarts a chip whose program hangs.

How this is known: the maker's firmware file (clocks at address 0x08009130, order at 0x08010590, pins at 0x080086F0, serial pins at 0x08006430, sensor bus pins at 0x0800805C, USB pins at 0x08004054, converter at 0x08008374, caches at 0x08004198, USB unit at 0x0800BF5C and 0x0800DACC, main task at 0x0800EF64); pull-ups of the buttons
from [the schematic](../overview/references.md#maker-schematic) sheet 1, R19 and R20. The times are worked out, not measured.

## Tasks and their order

After the start several jobs share one processor. A task is a job that sleeps until there is work for it, and its priority decides who goes first when two have work. From outside you can see this as gaps between reports.

The higher number goes first. The numbers are FreeRTOS priorities and can be used as they stand if you allow at least 33 levels. The names of the tasks in the file are on [the control board's firmware](../software/control-board-firmware.md#tasks-and-timers).

| Job | Priority | Stack (bytes) | Runs |
|---|---|---|---|
| Motion sensor | 32 | 1024 | at each signal of the sensor |
| Sending to the computer | 24 | 1024 | when a packet waits |
| Commands of the computer | 24 | 1024 | when bytes arrive |
| Main task | 24 | 2048 | at start, then sleeps |
| USB host | 24 | 2048 | at USB events |
| Display | 16 | 1024 | draws, then sleeps 500 ms |
| Timers: light, buzzer and buttons every 30 ms, battery every 50 ms | 2 | 24576 | when nothing else runs |

The last row is one task with four timers, which the main task starts one after another. The three timers of 30 ms always run in this order: light, buzzer, buttons (K1, then K2). So the beep of a click begins at the step after the click, 30 ms later.

Every 150 ms the battery timer is due in the same tick, and then it runs **before** the other three. The kernel keeps timers with the same time in the order in which they were set, and the battery timer was set 50 ms ago, the others only 30.
So the tone of the battery alarm begins in the same tick, or at the next step of the buzzer. You need no code for this if you use four FreeRTOS timers.

The timers stand below the display task. While the display is redrawn, about 33 ms (inferred), they wait and catch up afterwards, so a beep or a button event can come one step late. Nothing depends on this, and you may give the timers a higher priority.

How this is known: the maker's firmware file (task table at address 0x08018BBC, USB host task at 0x0800BD56, timer task at 0x0801815C and its stack at 0x08015EC2, periods and starts at 0x0800EFA2 to 0x0800EFD2, the kernel's sorted list at 0x08015F0C). The order was read, not watched on a board.

## The link to the computer

Two of these tasks serve the serial line, one for each direction. They must neither lose a move nor block on a damaged packet. The layouts and the code of the checksum are on the [protocol page](../api/control-board-serial-protocol.md#packet-layout).

### Receiving

The command task remembers which part of a packet it waits for. For each byte (in hexadecimal, as everywhere in code type):

1. Waiting for the first start byte: `AA` leads to step 2, all else stays here.
2. Waiting for the second: `55` leads to step 3; **anything else, also another `AA`, goes back to step 1.** So `AA AA 55 ...` loses its packet.
3. Function: 0 to 10 leads to step 4, 11 and above goes back to step 1.
4. Length: 0 leads to step 6, otherwise step 5.
5. Payload: collect as many bytes as the length says. There is no time limit.
6. Checksum: if it fits and the function has a job, carry the job out now, before the next byte is looked at. Then clear the packet store to zeros and go to step 1. A wrong checksum or a function without a job (0, 3, 6 to 9) is dropped in silence.

While the task works, up to 2047 bytes can wait in the buffer in front of it. That is 25 moves of all 24 servos (81 bytes each), or about half a second of work. Bytes that find it full are lost.

**The payload's length is not checked** against what the command needs. Extra bytes are ignored. If bytes are missing, the original acts on what lies in its store: the packet's checksum in place of the first missing byte, then zeros.
So if a move names more servos than it holds, the original goes on and takes the checksum, and after it 0, for the missing IDs, each with position 0.

A copy should drop a packet that is too short, and drop it whole: if a move or a stop names more servos than it holds, move none. The robot's own programs never send such a packet.

### Where the numbers stand

The table gives the payload of every command that the board must take, and with it the shortest length to accept. Payload byte 0 comes first; numbers of 2 bytes have the low byte first.

| Function | Payload | Length |
|---|---|---|
| 0x01 light | light number; time on, time off, count (2 bytes each) | 7 |
| 0x02 buzzer | pitch, time on, time off, count (2 bytes each) | 8 |
| 0x04 hobby servos | subcommand, then as [below](#hobby-servo-numbers) | 2 to 6 |
| 0x05, subcommand 0x01, move | `01`; time (2 bytes); number of servos; then for each its ID and its position (2 bytes) | 4 + 3 for each servo |
| 0x05, subcommand 0x03, stop | `03`; number of servos; their IDs | 2 + 1 for each servo |
| 0x05, subcommands 0x10, 0x20, 0x38 | subcommand; servo ID; the value (1 byte) | 3 |
| 0x05, subcommands 0x30, 0x34 | subcommand; servo ID; two values (2 bytes each) | 6 |
| 0x05, all others | subcommand; servo ID | 2 |
| 0x0A text | line; number of characters; the characters | 2 + the characters |

These are the layouts that the maker's library sends, so the light and the move stand here as the copy needs them, not as the published file reads them.

### Sending

Every report and reply is a complete packet put at the end of one queue of 64. Nothing has precedence, so a servo reply waits behind the motion reports made before it.

If the queue is full, the sender waits up to 10 ms and then the packet is lost. The line carries about 100000 bytes a second and the reports need about 3500, so this does not happen in normal use.

How this is known: the maker's firmware file (parser at address 0x0801152C, buffer at 0x080113FC, queue at 0x08008592 and 0x08013740, builder at 0x08011B10); the layouts from the maker's code, `ros_robot_controller_sdk.py`.

## The servo bus

The most important packets are those for the servos, which the command task passes on over one wire. The board is the only master there, so it starts every exchange and must switch between talking and listening. The pins PE7 and PE8 do that; both are low when idle.

### One exchange

One command runs at a time:

1. Set PE8 low, then PE7 high. Clear the receive store to zeros. Start a time limit of 5 ms.
2. Send `55 55`, servo ID, length, command, parameters and checksum. The next byte goes out whenever the last has moved on.
3. When the last bit has left, a command without an answer is finished. For a read, set PE8 high, then PE7 low.
4. Collect the answer: `55`, `55`, ID, length, command, parameters, checksum. A length above 7 starts the search anew. The parameters number the length less 3.
5. If the checksum fits, the read has succeeded. If not, search anew until the time limit ends.
6. After success, or 5 ms after step 1, set PE8 and PE7 low. The next command may follow at once.

The search for the start is simple. Any byte but `55` begins it anew, and after two `55` the next byte is the ID, even if it is a third `55`. So one stray `55` directly before an answer spoils it, and the read ends as "no answer".
The original looks at no error flag of the serial unit: a byte with a wrong stop bit is taken like any other, and the checksum decides. A byte that the switching of PE8 might make is harmless unless it is `55`. A copy should also read the data register when only the overrun flag is set, or that interrupt may never end.

The 5 ms are counted in ticks of 1 ms, so the true limit lies between 4 and 5 ms. It covers the request (0.52 ms) and the whole answer (0.69 ms for two value bytes). There is no second try and no pause between commands.

### Which answers to accept

The original looks only at the checksum. It does not compare the answer's ID, its command number and its length, so an answer with too few parameters counts, and the missing bytes are 0.

Answers of some lengths fail in the original even if they are correct. With length 6 it takes the first parameter for the checksum. With 3 or less it goes on collecting until the time limit, past the end of its store. No servo answers with these.

**A copy should compare all three, with one exception: a question to ID 254 accepts an answer from any ID**, because 254 addresses every servo and the one that answers gives its own ID. Without the exception the library's reading of an unknown ID and the
[set-up of a new servo](commissioning.md#4-give-each-servo-its-number-and-its-limits) fail. Treat a wrong ID, command or length, and a length below 3, like a wrong checksum: search anew until the time limit ends, then report "no answer".

### Subcommands that write

Function 0x05 has 19 subcommands. These ten send something to a servo, and the computer gets no reply. The board changes some numbers before it passes them on, so copy the last column too. The library's names are on the [protocol page](../api/control-board-serial-protocol.md#command-index).
Mind 0x0B: the library calls it "enable", but it [releases the servo](../api/servo-control.md#holding-force).

| Subcommand | Servo command | Parameters sent | What the board does with the numbers |
|---|---|---|---|
| 0x01 move | 0x01 | position, time (2 bytes each) | a position above 1000 becomes 1000; the time is passed on as it is, also above 30000; servos are served in the order of the packet; the ID is not checked, so 254 moves all |
| 0x03 stop | 0x0C | none | one stop command for each ID in the list |
| 0x0B release | 0x1F | 0 | the 0 is the board's own |
| 0x0C hold | 0x1F | 1 | the 1 is the board's own |
| 0x10 set ID | 0x0D | new ID | passed on unchecked |
| 0x20 set offset | 0x11 | offset (1 byte) | passed on unchecked |
| 0x24 save offset | 0x12 | none | there is none |
| 0x30 set angle limits | 0x14 | two positions (2 bytes each) | each above 1000 becomes 1000; the smaller goes first |
| 0x34 set voltage limits | 0x16 | two voltages (2 bytes each) | the first number is raised to 4500, the second cut to 14000, then the smaller goes first; 20000 and 5000 go out as 5000 and 20000 |
| 0x38 set temperature limit | 0x18 | limit (1 byte) | above 100 becomes 100; the board reads the byte as unsigned, so a negative number of the library (`FF` for -1) becomes 100 too |

### Subcommands that read

The other nine ask one servo for a value. The table gives the servo command to send and the size of the value that goes back to the computer:

| Subcommand | Servo command | Value bytes in the reply |
|---|---|---|
| 0x05 position | 0x1C | 2 |
| 0x07 supply voltage | 0x1B | 2 |
| 0x09 temperature | 0x1A | 1 |
| 0x0D holding state | 0x20 | 1 |
| 0x12 ID | 0x0E | 1 |
| 0x22 offset | 0x13 | 1 |
| 0x32 angle limits | 0x15 | 4 |
| 0x36 voltage limits | 0x17 | 4 |
| 0x3A temperature limit | 0x19 | 1 |

**Every read gets exactly one reply**, also when the servo is silent. This matters, because the maker's library waits for it without a time limit. The reply holds, in this order:

1. the servo ID **of the question** (254 if 254 was asked; the servo's own ID is then the value),
2. the subcommand,
3. the status: `00` answered, `FF` no answer,
4. the full number of value bytes. After "no answer" they mean nothing; send zeros.

How this is known: the maker's firmware file (transaction at address 0x08013FE8, interrupt at 0x0800A1C8, receiver at 0x08013BD0 with the odd lengths at 0x08013C88 and 0x08013CA8, subcommands at 0x08011748, reading the ID at 0x08011960, limits at 0x08013D34, 0x08013E54, 0x08013EBC and 0x08013F08).

## Hobby servo numbers

The library can also ask for hobby servos, small servos whose position is set by the width of a pulse. The board has none. But the examined board answers this function, 0x04, and the maker's library waits for ever if a board does not, so a copy must answer too.

The published file has no such job. The maker's source for its other boards has one, and it gives the same resting answers. What follows is taken from there, so for this board it is inferred.

| Subcommand | Action for the numbers 1 to 4 |
|---|---|
| 0x01, several: time (2 bytes), count, then number and pulse width (2 bytes) for each; 0x03, one: time, number, pulse width | the width is limited to 500 to 2500 and the time to 20 to 30000 ms; the value moves in equal steps every 20 ms and arrives after the time |
| 0x05 | reply: number, `05`, the present width (2 bytes), also in the middle of a move; the offset is not in it |
| 0x07 | sets the offset, limited to -100 to 100, no reply |
| 0x09 | reply: number, `09`, offset (1 byte) |

A move has `n = time / 20` steps, cut to a whole number. With `r` steps still to go, the present width is `target + (start - target) * r / n`, where the second part is cut to a whole number toward 0; `start` is the present width when the move began, also if another move was under way, and `target` the width asked for. The sister boards work this out in float32, so theirs can differ by 1 at a rare step.

The steps of 20 ms come from a clock that runs all the time, not from the packet. So the first step follows 0 to 20 ms after the command, and a read during a move can differ by one step from board to board. A new command takes effect at the next step.

At start all widths are 1500 and all offsets 0. Numbers above 4 get no reply. The sister boards do not catch the number 0 and read a wrong place in memory; a copy ignores it.

If you only want to serve the robot's programs, answer `05` with 1500 and `09` with the last offset.

How this is known: the resting answers were measured on 2026-12-28; the rest is the maker's code for [board version 1.2](../overview/references.md#maker-rrc-v1-2-firmware-source) and its [Lite board](../overview/references.md#grzegorzewskiszymon-rrc-lite-firmware-source).

## The jobs for the small devices

The jobs so far answer the computer. The others watch or drive the devices around the board, and most of them report without being asked. Each is written out on [sensor, display and controls](control-board-firmware-devices.md); this table shows how they join the link described here.

| Job | Paced by | Function on the link |
|---|---|---|
| [Motion sensor](control-board-firmware-devices.md#motion-sensor) | the sensor's signal, about 112 times a second | sends 0x07 |
| [Battery](control-board-firmware-devices.md#battery) | a timer; every 21st run of 50 ms reports | sends 0x00 |
| [Light and buzzer](control-board-firmware-devices.md#light-and-buzzer) | a timer, every 30 ms | takes 0x01 and 0x02 |
| [Buttons](control-board-firmware-devices.md#buttons) | a timer, every 30 ms | sends 0x06 |
| [Display](control-board-firmware-devices.md#display) | its own task, 500 ms after the last drawing | takes 0x0A |
| [Gamepad](control-board-firmware-devices.md#gamepad) | the USB host, every 50 ms | sends 0x08 |

## Failures

Each of these jobs can fail, and in none of the cases below does the board stop the servos or lower the robot. The table says what the original does, so that you know what stays as it was.

| Failure | What the original does |
|---|---|
| Crash (any processor fault), or the crystal fails | stops in an endless loop until reset; no output is touched, so servos keep their last order, light and bus pins their level, and the buzzer pin may stay high |
| Damaged byte from the computer | the receiver starts anew at the beginning of its ring, but the copy routine goes on from the old place, so up to 2047 meaningless bytes can enter the buffer; the parser finds the next good packet by itself |
| Servo silent | reply with status `FF` within 5 ms |
| Sensor or display silent | nothing; no report, no message. If the sensor still signals but its answers fail, reports of zeros |
| Computer silent | nothing |

The first row is the worst, because only a reset brings the board back. A copy can do better in three points (proposals of this spec, not tried on a board):

- **Start the chip's watchdog** with about 2 seconds and feed it from the battery job. That job has the lowest priority, so it runs only if nothing above it hangs. After a watchdog reset the servos still hold, because the start sends them nothing.
  There is one catch. If a program on the computer keeps the serial line RTS switched on at that moment, the chip starts its loader instead of your program (inferred from the schematic) and stays silent until someone presses `RST` with the port closed.
  Start the watchdog all the same. The maker's library switches RTS off before it opens the port, and a board that hangs would be silent anyway.
- **Set PE7, PE8 and PA8 low** in the fault routine.
- **Set the ring's reading place to 0** after a line error.

How this is known: the maker's firmware file (addresses 0x08007E00, 0x08008EF4, 0x08011C90 and 0x080112E0); none was provoked. RTS: [the schematic](../overview/references.md#maker-schematic) sheet 1, Q4, and the start of the class `Board` in the maker's `ros_robot_controller_sdk.py`.

## Check your copy

These tests tell a wrong copy from a right one. Test on a bare board with no servo connected, or with one free servo, never on a standing robot. For the packets that set an ID, an offset or limits take the servo off as well, because a servo [keeps these settings](../api/servo-control.md#settings-that-a-servo-keeps) without power.

Packets that begin with `AA 55` run between computer and board, those with `55 55` on the servo bus. They were worked out from the rules above; the reads were also answered in this form by the examined board.

A firmware is complete when it has passed four sets of tests, in this order:

1. the tables below, for the link and the servo bus;
2. the tests of the [small devices](control-board-firmware-devices.md#check-your-copy);
3. [stage 3](commissioning.md#3-check-the-boards-packets) and [stage 4](commissioning.md#4-give-each-servo-its-number-and-its-limits) of the way to a walking robot, with a real supply and one real servo;
4. the rows on the [control board](acceptance-tests.md#supplies-and-control-board) in the test of the finished robot.

Sets 1 and 2 need little hardware: feed the bytes to your code on a PC first.

### Reports and servo reads

Begin here, because these tests move nothing:

| Send, or do | Expect |
|---|---|
| Listen after power-on | `AA 55 00 03 04 ...` every 1.05 s, the first after about 1 s; function 0x07 about 112 times a second; no servo packet |
| `AA 55 05 02 05 1E B3` (position of servo 30, which does not exist) | on the servo bus `55 55 1E 03 1C C2`; within 6 ms the reply `AA 55 05 05 1E 05 FF 00 00 AF` |
| `AA 55 05 02 05 01 6F`, and servo 1 answers `55 55 01 05 1C 91 02 4A` | reply `AA 55 05 05 01 05 00 91 02 D5`, position 657 |
| `AA 55 05 02 12 FE D8` (which ID?), with one servo alone on the bus that has ID 7 | `55 55 FE 03 0E F0`; the servo answers `55 55 07 04 0E 07 DF`; reply `AA 55 05 04 FE 12 00 07 16`. A copy that insists on ID 254 in the answer replies `FF` and is wrong |
| Position of servo 1 again, but the answer comes from servo 2: `55 55 02 05 1C 91 02 49` | the original takes it: `AA 55 05 05 01 05 00 91 02 D5`; a copy that compares: `AA 55 05 05 01 05 FF 00 00 BC` |
| `AA AA 55 05 02 05 01 6F` | nothing (a copy may answer) |
| Position of servo 1 again, but the answer has a `55` too many: `55 55 55 01 05 1C 91 02 4A` | the original finds no answer: `AA 55 05 05 01 05 FF 00 00 BC` after 5 ms (a copy may find it) |

The other seven reads differ only in their numbers, but a mixed-up number shows nowhere else. The table gives each with an answer that servo 1 could send:

| Send | Servo bus, question | Servo bus, answer | Reply |
|---|---|---|---|
| `AA 55 05 02 07 01 FE` (supply voltage) | `55 55 01 03 1B E0` | `55 55 01 05 1B 20 2B 93` | `AA 55 05 05 01 07 00 20 2B AB`, 11040 mV |
| `AA 55 05 02 09 01 22` (temperature) | `55 55 01 03 1A E1` | `55 55 01 04 1A 23 BD` | `AA 55 05 04 01 09 00 23 34`, 35 degrees |
| `AA 55 05 02 0D 01 19` (holding state) | `55 55 01 03 20 DB` | `55 55 01 04 20 01 D9` | `AA 55 05 04 01 0D 00 01 35`, holds |
| `AA 55 05 02 22 01 C0` (offset) | `55 55 01 03 13 E8` | `55 55 01 04 13 FB EC` | `AA 55 05 04 01 22 00 FB F4`, -5 |
| `AA 55 05 02 32 01 2C` (angle limits) | `55 55 01 03 15 E6` | `55 55 01 07 15 00 00 E8 03 F7` | `AA 55 05 07 01 32 00 00 00 E8 03 89`, 0 and 1000 |
| `AA 55 05 02 36 01 17` (voltage limits) | `55 55 01 03 17 E4` | `55 55 01 07 17 94 11 B0 36 55` | `AA 55 05 07 01 36 00 94 11 B0 36 DB`, 4500 and 14000 mV |
| `AA 55 05 02 3A 01 5A` (temperature limit) | `55 55 01 03 19 E2` | `55 55 01 04 19 55 8C` | `AA 55 05 04 01 3A 00 55 2B`, 85 degrees |

### Servo commands

A free servo with one of these IDs obeys, so keep your fingers away from its horn:

| Send, or do | Expect on the servo bus |
|---|---|
| `AA 55 05 0A 01 F4 01 02 01 F4 01 02 B0 04 44` (servo 1 to 500, servo 2 to 1200, 500 ms) | `55 55 01 07 01 F4 01 F4 01 0C`, then at once `55 55 02 07 01 E8 03 F4 01 15`; no reply |
| `AA 55 05 07 01 F4 01 02 01 F4 01 D8` (two servos promised, one given) | from a copy nothing |
| `AA 55 05 04 03 02 01 02 4B` (stop 1 and 2) | `55 55 01 03 0C EF`, then `55 55 02 03 0C EE` |
| `AA 55 05 02 0B 17 F3`, then `AA 55 05 02 0C 17 9D` | `55 55 17 04 1F 00 C5` (release), then `55 55 17 04 1F 01 C4` (hold) |
| `AA 55 05 06 30 01 B0 04 C8 00 35` (angle limits 1200 and 200), servo disconnected | `55 55 01 07 14 C8 00 E8 03 30` |
| `AA 55 05 06 34 01 20 4E 88 13 B7` (voltage limits 20000 and 5000), servo disconnected | `55 55 01 07 16 88 13 20 4E D8` |
| `AA 55 05 03 38 01 FF 50` (temperature limit, byte `FF`), servo disconnected | `55 55 01 04 18 64 7E`, which is 100 |
| `AA 55 05 03 10 01 05 EB` (servo 1 gets the ID 5), servo disconnected | `55 55 01 04 0D 05 E8` |
| `AA 55 05 03 20 05 0A 4F` (offset 10 for servo 5), then `AA 55 05 02 24 05 0B` (save it), servo disconnected | `55 55 05 04 11 0A DB`, then `55 55 05 03 12 E5` |
| `AA 55 05 07 01 40 9C 01 FE FF FF 4A` (all servos to 65535 in 40000 ms), servos disconnected | `55 55 FE 07 01 E8 03 40 9C 32`: position 1000, ID and time unchanged |
| Send 25 moves for 24 servos at once, no servos needed | all 600 servo packets come out, in order, in 0.5 to 0.6 s, and motion reports go on meanwhile |

### Hobby servo replies

These need no servo at all, because the board only keeps the numbers:

| Send | Expect |
|---|---|
| `AA 55 04 02 05 01 E0` and `AA 55 04 02 09 01 AD` | `AA 55 04 04 01 05 DC 05 53` and `AA 55 04 03 01 09 00 8E` |
| `AA 55 04 07 01 3C 00 01 01 41 06 79` (hobby servo 1 from 1500 to 1601 in 60 ms) | the present width is 1534, 1568 and 1601 after the three steps |

The checks on the whole robot are on [check a rebuilt robot against the original](acceptance-tests.md).

## What to copy, and what not

If you change something, first see which oddities the robot's programs rely on. These must stay:

- Subcommand 0x0B releases, although the library calls it "enable".
- Every read is answered.
- Resting offsets of the motion sensor stay in its reports.
- `01` is sent at the press of a button.
- The board acts on moves without any acknowledgment.

These faults should not be copied, and the original programs cannot notice that you corrected them:

| Fault of the original | What a copy does |
|---|---|
| The gaps in two packet layouts | uses the [layouts that the library sends](#which-behavior-a-copy-needs) |
| Payload lengths that nobody checks | [drops a short packet whole](#receiving) |
| Packets that are lost from memory when the queue is [full](#sending) | keeps the packets themselves in the queue, 64 places of 29 bytes (the motion report, the longest); then a dropped packet leaves nothing behind |
| Answer IDs that nobody checks | [compares ID, command and length](#which-answers-to-accept) |
| Sensor transfers that nobody checks, and a sensor set-up without lock or second try | [checks, locks and repeats](control-board-firmware-devices.md#what-to-do-better) |
| The two self-test bits of the sensor that are never cleared | [never sets them](control-board-firmware-devices.md#what-to-do-better) |
| The click counter that is never cleared | [clears it after 300 ms](control-board-firmware-devices.md#buttons) |
| The text that overruns its store | [cuts at 23 bytes](control-board-firmware-devices.md#display) |
| A display that is set up only once | [repeats the set-up](control-board-firmware-devices.md#display) |
| No watchdog | [starts it](#failures) |

What the examined board still shows is on [known problems](../overview/known-problems.md).

**Next:** [Sensor, display and controls](control-board-firmware-devices.md), the other half of this program. Then the [board driver program](board-driver-program.md), the other end of the link.

## Open questions

A copy made from this page serves the robot's programs. What stays open is how far the examined board's own version differs from the published file.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Hobby servo numbers:** with the robot supported and its programs stopped, set the offset of number 1 to 5, read it, set it back to 0; then ask for the offset of number 5 and note whether an answer comes within a second.
- TODO(teardown-measure): **The servo bus:** with a logic analyzer on the servo wire, PE7 and PE8, record one position read and one move of several servos: the time from request to answer, and the pause between two moves.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>12 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code)): src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position (time at bytes 1 and 2, number at byte 3, servos from byte 4)
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 1
  - sheet 1, buttons BOOT and RST
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))
  - address 0x08008E18 (USART1)
  - address 0x080117DE (move command: time at bytes 2 and 3, number at byte 4, servos from byte 6)
- [Sister board v1.1: lessons and source](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t) ([details](../overview/references.md#maker-rrc-v1-1-lesson-sources))
- [Sister board v1.2: firmware source](https://drive.google.com/drive/folders/1aiteOKENV2LRGudNa0ktd-nDvCHS4nhR#RosRobotControllerM4-armclang.rar) ([details](../overview/references.md#maker-rrc-v1-2-firmware-source))
- [STM32F407 data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf) ([details](../overview/references.md#st-stm32f407-data-sheet)): section 8
- [STM32F407 reference manual](https://www.st.com/resource/en/reference_manual/dm00031020-stm32f405-415-stm32f407-417-stm32f427-437-and-stm32f429-439-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32f407-reference-manual)): section 2.3.1
- [STM32 boot mode note (AN2606)](https://www.st.com/resource/en/application_note/cd00167594-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32-boot-mode-application-note))
- [QMI8658A data sheet](https://www.qstcorp.com/upload/pdf/202512/13-52-25%20QMI8658A%20Datasheet%20Rev%20D.pdf) ([details](../overview/references.md#qst-qmi8658a-data-sheet))
- [U8g2](https://github.com/olikraus/u8g2) ([details](../overview/references.md#olikraus-u8g2-source))
- [Community copy of the Lite firmware](https://github.com/GrzegorzewskiSzymon/RosRobotController) ([details](../overview/references.md#grzegorzewskiszymon-rrc-lite-firmware-source))
- [Reading and writing the Lite board from Linux](https://github.com/hmarthens1/rpi5-ros2-rrclite/blob/4991dc22cedf46aa15f900b19e5c4e4ce6d7d5d1/Lab_02/index.md) ([details](../overview/references.md#hmarthens1-rrc-lite-firmware-lab)): (reading protection; written for a related board)

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
