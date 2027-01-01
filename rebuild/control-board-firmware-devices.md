<!--
title: "Control board firmware: sensor, display and controls"
description: "How to write the firmware's jobs for the small devices -- motion sensor, battery, light, buzzer, buttons, display and gamepad, step by step with every register, byte and time, and tests."
part: rebuild
status: draft
order: 21
group: Control board firmware
-->
# Control board firmware: sensor, display and controls

Seven jobs of the control board's firmware look after its small devices. They read the motion sensor, the battery, the two buttons and the gamepad and report them to the computer, and they drive the light,
the buzzer and the display. The robot's programs need the reports to know its tilt, its battery and what a person presses, and nobody has to ask for them. These jobs run beside the one that serves the servos, which is on
[control board firmware design](control-board-firmware-design.md). Remember one consequence: when a device falls silent, its report just stops, and no message says so.

This page rests on the maker's published firmware file, read by examining its machine code, and on what the examined board reported on 2026-12-28. Nothing here was tried by loading a program on a board, and the examined board probably holds another version than the file.

Read first: [control board firmware design](control-board-firmware-design.md), for the pins, the tasks, the send queue and the way to load a program. The packets are on [control board reports](../api/control-board-reports.md).

The drawing shows which job serves which device. Everything for the computer leaves through one queue, and one group of timers serves battery, buttons, light and buzzer.

```mermaid
flowchart TB
  S[Motion sensor] -->|readings| I[Motion sensor task]
  B[Battery] -->|voltage| T[Timers]
  K[Buttons K1, K2] -->|pressed or not| T
  G[Gamepad receiver] -->|its report| U[USB host]
  C[Command task] -->|patterns| T
  C -->|text| D[Display task]
  I --> Q[Send queue]
  T --> Q
  U --> Q
  T -->|voltage| D
  T --> L[Light, buzzer]
  D --> O[Display]
  Q -->|reports| PC[Computer]
```

## How it works: one press of a button

Follow a short press of button K1. A timer looks at the button's pin every 30 ms. When two looks in a row find it pressed, the button job builds the event `01`, pressed, and puts the packet into the queue to the computer. When two looks find it released, the job sends
`10`, released, and directly after it `20`, a click: `AA 55 06 02 01 20 A1`.

The click also orders a beep. At its next step, 30 ms later, the buzzer job takes the order and starts the tone. A second timer, one of the chip's own, now switches the buzzer's pin up and down until the buzzer job ends the tone.

The other devices follow the same way: look, work it out, report. They differ in what sets the pace. The battery, the light and the buzzer hang on the same timers as the buttons. The motion sensor calls by a signal of its own, and the gamepad's receiver is asked every 50 ms.

This has two consequences. Every time on this page that a timer makes is a multiple of its step, 30 or 50 ms, so a beep of 100 ms lasts 120. And a missing motion sensor or display does not stop the other reports.

On this page a number in code type, such as `3C`, is hexadecimal, and a register, a numbered setting place inside a chip, is named by its address.

## Motion sensor

The motion sensor gives the steadiest of the reports, and the computer's filters rely on its scale. The sensor hangs on two wires that the program switches itself; its address there is `6A` (7 bits). What it measures is on [IMU](../hardware/imu.md).

### Setting it up

The task writes the sensor's settings at each start of the board. "Set" means: read the register, change only the named bits, write it back.

1. Write `B0` to register `60` (restart). Read `4D` at once and then every 10 ms until it is `80`, for at most 500 ms. A read that the chip does not acknowledge counts as "not yet". Then set bit 6 of `02`. If `80` never comes, the original leaves out this bit and step 2 and goes on with step 3; a copy [stops here and begins again](#what-to-do-better).
2. Read `00`. If it is `05`, write `80` to `09`. If not, leave that write out and go on all the same.
3. Wait 50 ms, do steps 1 and 2 once more, wait 50 ms.
4. Acceleration: `03` bits 4 to 6 to 1 (+-4 g), bits 0 to 3 to 6; `06` bit 0 to 1, bits 1 and 2 to 0; `03` bit 7 to 1.
5. Turning rate: `04` bits 4 to 6 to 2 (+-64 degrees per second), bits 0 to 3 to 6; `06` bit 4 to 1, bits 5 and 6 to 3; `04` bit 7 to 1.
6. `08` bit 1 to 1, then bit 0 to 1 (both sensors on); `02` bit 4 to 1 (signal pin on); `08` bit 5 to 0 (signal at every new reading).

The registers end as listed on [buses and registers](../hardware/buses-and-registers.md#register-settings), which also says what each value means. A copy should [leave out bit 7](#what-to-do-better) in steps 4 and 5.

### Taking a reading

From now on the sensor sets the pace. For each reading:

1. Wait for the rising edge on PB12. If several came while the task was busy, they count as one.
2. Take the lock of the two wires, so that the display task keeps off them. Read 6 bytes from `35` (acceleration x, y, z), then 6 bytes from `3B` (turning rate x, y, z). No status register is read. Release the lock.
3. Each value is a signed 16-bit number, **the byte at the lower address is the low one**. Divide acceleration by 8192 (g) and turning rate by 512 (degrees per second).
4. Send the six numbers as float32, low byte first, with function 0x07. Nothing is subtracted, turned or smoothed.

The signal needs no clearing. By the [QMI8658A data sheet](../overview/references.md#qst-qmi8658a-data-sheet) section 6.3 it is a short pulse at each new reading that ends by itself, so after a missed edge the next one comes with the next reading.

The byte order can mislead you. Bit 5 of register `02` stays 1, its value after a restart, and the data sheet calls that "big-endian", which seems to demand the other order. Do not follow it: the maker's drivers for this chip leave the bit at 1 and take the low byte first,
and the examined robot reads 1.00 g at rest. Your test is the same: if a level board does not read about 1 g along z, the byte order is wrong.

The rate is 112.1 a second by the data sheet of the A type; about 114 were counted on the examined robot, so it probably has the A type (inferred).
The C type would give 125 with the same setting. Keep the setting for either type, because the robot's programs only need more than 100.

### What to do better

The original can lose a setting without noticing, for two reasons. It does not take the wire lock during set-up, although the display task may be using the same wires then. And it does not notice a read that no chip acknowledged: the value counts as 0.

So a "set" after a failed read writes the named bits alone and clears all others, and a write of a range, a rate or a filter mode that fails ends step 4 or 5 at that point. A setting lost in one of these ways would leave a sensor that never signals.
That may be the cause of the [silent sensor](../hardware/imu.md#known-limits) seen on USB power, but this was not shown. A failed reading is sent as three zeros, which no working sensor gives for the acceleration.

A restart that is never confirmed is a third way to fail. Without bit 6 of register `02` the sensor does not move on to the next address by itself, so every reading of 6 bytes would be wrong. The original does not notice this either.

The first look at `4D` comes too early, which is a fourth. By sections 3.3 and 7.4 of the data sheet a restart takes up to 15 ms, and nothing may be written during it. But `4D` shows `80` after every good restart, the one at power-on included, so an immediate look may still find the old `80` (inferred). Then the original writes to a chip that is still starting. The data sheet does not say whether the chip acknowledges a transfer in that time.

So a copy treats the set-up as one piece that succeeds or fails:

- Send the first `B0` no sooner than 20 ms after the board has started, because the sensor also needs its 15 ms after power-on. After each `B0`, wait 20 ms before the first look at `4D`. During the 500 ms that follow, a look that is not acknowledged, or that shows another value, means "not yet" and not "failed".
- Take the lock for each transfer, and read back the registers `02`, `03`, `04`, `06`, `08` and `09` after writing them. Do not read back `60`: the data sheet lists it for writing only, and the chip restarts at that moment.
- The set-up has failed as soon as any other transfer is not acknowledged (the write of `B0` included), one of the six registers reads back wrong, register `00` does not hold `05`, or `4D` does not show `80` within the 500 ms. Stop there, wait one second, and begin again at step 1. Without a sensor chip the first write already fails, so there is one short attempt a second.
- Begin again as well whenever no signal has come for one second, right after a good set-up or at any time later.
- Send nothing after a failed reading.

**Leave out bit 7 of `03` and `04` in a copy**, so that the registers end as `16` and `26` instead of `96` and `A6`. The bit starts a self-test that the program never ends. By section 13 of the data sheet the end of a self-test holds the signal pin high until the bit is cleared,
and the pin's rising edge is all that this program waits for. The maker's [source for its sister board](../overview/references.md#maker-rrc-qmi8658-source) leaves the bit off.
Range, rate and scale do not depend on it (inferred; not tried on this board). Set it only if you want the original's registers bit by bit.

How this is known: the maker's firmware file (task at address 0x0800FAB8, restart at 0x0800EA3C, identity at 0x0800EAF4, acceleration at 0x0800E8D0, turning rate at 0x0800E684, reads at 0x0800E594 and 0x0800E528, the looks at `4D` at 0x0800EA80, the test for a failed transfer at 0x0800E300 and 0x0800E920); the scale of the
examined robot's readings, measured; bit 5 in the QMI8658A data sheet, table 23, and register `60` in its table 20. The wait of 20 ms is this spec's proposal, not tried.

## The wires shared by sensor and display

The sensor's readings and the display's picture travel over the same two wires, PB10 (clock) and PB11 (data). They form an I2C bus: the board calls one chip by its address, and the chip acknowledges each byte. The original makes the signals by switching pins. The chip's own I2C2 unit has the same two pins and does the job as well.

If you switch pins, these are the signals of the original, with waits in microseconds:

- **Start:** data high and directly after it clock high, 4; data low, 4; clock low. Keep this order, because at a new start without a stop the clock is low, and a data wire that rises after the clock would be a stop. **Stop:** clock and data low, 4; clock high and directly after it data high, 4.
- **Sending a bit:** data, 2; clock high, 2; clock low, 2. **Reading a bit:** clock low, 2; clock high, look at the data at once, 1.
- **Acknowledge of the chip:** data as input, 1; clock high, 1; then look at the data up to 251 times until it is low; clock low. If it stays high, send a stop and end the transfer as failed. There is no second try.
- **Own acknowledge** after each byte read: clock low **first**, then data as output and low, 2; clock high, 2; clock low. After the last byte the data goes high instead. If the data moved while the clock is still high from the last bit, the chip would take it for a start or a stop.
- **Reading registers:** start, `D4`, register, a new start without a stop, `D5`, the bytes, stop. **Writing one:** start, `D4`, register, value, stop.

This is about 150000 bits a second (inferred from these waits; by the instructions in its wait loop one such microsecond lasts 0.75 to 1). A bus at 100000 to 400000 bits a second serves both chips.

A lock, which only one task can hold at a time, keeps the two users apart. The display task holds it for one transfer at a time, at most 26 bytes or about 1.5 ms (inferred). So a redraw delays a reading but never loses one, because a new one comes only every 8.8 ms.
A text command takes the same lock while it copies the text.

How this is known: the maker's firmware file (addresses 0x08007E6C to 0x080082E0; the lock at 0x08015888 and 0x0800FB10).

## Battery

The battery needs no bus, only the analog pin PB0. One calculation, run every 50 ms, gives the voltage to the computer, the display and the alarm. It compares the battery with a fixed voltage inside the chip, the reference:

1. Take the two results of the measurement started last time: `R` for the chip's reference, `P` for pin PB0. If `R` is 0 or 4095, keep the old voltage and go to step 4.
2. `V = 1210 / R * P * 11`, in millivolts. 1210 is the reference's voltage in mV, 11 the divider of 100 and 10 kiloohm. If `V` is above 20000, take 0.
3. If the kept voltage `S` is 0, `S = V`. Otherwise `S = 0.95 * S + 0.05 * V`. So there is no slow climb after power-on.
4. Start the next measurement.
5. At every 21st run send function 0x00 with byte `04` and `S` rounded to a whole number, a half upward (2 bytes), and hand the same number to the display.
6. If `S` is below 9600 and above 4900, add 1 to a counter, otherwise set it to 0. When it reaches 201, order five tones of 1900 Hz (800 ms on, 200 ms off) and set it to 0.

The run that first finds `S` too low already counts as 1, so the alarm comes 200 steps, or 10.00 s, after it. While the battery stays low it comes again every 201 steps, or 10.05 s. Tones that have begun are played to the end even if the voltage recovers. The board does nothing else about a low battery.
What that means for the robot is on [power](../hardware/power.md#voltages-at-which-something-happens).

The original has no calibration of this number: 1210 is the same in every board, and no command changes it. The reference may lie anywhere from 1180 to 1240 mV, and with the two resistors the reading may be [4.3 percent off](../hardware/sensors.md#battery-voltage). So a board that is more than 5 percent off has a fault, such as a wrong resistor, and needs a repair and not a correction. In firmware of your own you can take the error out (not tried). Measure the battery with a meter while the board reports a steady value, and put `1210 * meter / report` in place of 1210. The low-battery alarm at 9600 is then right too, because it uses the same number.

How this is known: the maker's firmware file (address 0x0800EFE8 to 0x0800F1FE); the range of the reference from the [STM32F407 data sheet](../overview/references.md#st-stm32f407-data-sheet) table 72.

## Light and buzzer

The battery alarm, a clicked button and the computer all order their tones at one place. Light and buzzer follow the same small pattern machine, stepped every 30 ms. An order carries time on, time off (both ms) and a count; the buzzer's carries a pitch too.

1. At each step, first look for a waiting command. If there is one, take it, forget the pattern under way, and begin it in this same step. Up to five commands wait, one is taken per step, a sixth is dropped.
2. Begin: if the time on is 0 (or the pitch is 0), switch off and end. Otherwise switch on and set the clock `t` to 0. If the time off is 0, stay on for ever, whatever the count says.
3. While on: add 30 to `t`; when `t` is at least the time on, switch off.
4. While off: add 30 to `t`; when `t` is at least time on plus time off, subtract that sum from `t`. If the count is 1, end. Otherwise switch on again and lower the count by 1; a count of 0 stays 0 and means without end.

Times are therefore rounded up to the next step, and the rest is carried over, so a long pattern keeps its average pace. A time off of 10 ms is not 0 and does not make an endless tone. The maker's start beep (1900 Hz, 200 ms, 10 ms, once) lasts 210 ms.

**The tone:** a pitch below 10 is silence, above 20000 counts as 20000. With `n = 100000 / pitch`, cut to a whole number, one wave is `n` steps of 10 microseconds: PA8 is high for `n / 3` steps, cut to a whole number, and low for the rest. The count starts at 0 with each new
tone, and the pin first goes high when one wave of silence has passed; nobody hears that. Without a tone PA8 stays low.

**The light:** only light number 1 exists; other numbers are ignored. `LED1` keeps the level from the start (lit) until the first light command. Where that command holds its three times is one of the points in which a copy [must not follow the file](control-board-firmware-design.md#which-behavior-a-copy-needs).

How this is known: the maker's firmware file (light at address 0x0800FBA4, buzzer at 0x0800F7E4, tone at 0x0800F6C0 and 0x08009220).

## Buttons

The buttons are looked at in the same step of 30 ms. A level counts only when two looks in a row agree, so an event comes 30 to 60 ms after the finger. At a look that differs from the one before, only the clock goes on; none of the steps below is taken.

Each button has a clock `t`, which grows by 30 ms at every look, and a click counter `c`, 0 at the start. Both buttons count as up at the start, so one that is held at power-on gives `01` at the second look. What each event byte means is on the
[reports page](../api/control-board-reports.md#buttons-0x06).

1. **Goes down:** send `01`. If `t` is below 300 and `c` is not 0, add 1 to `c`; send `40` if it is now 2, or `80` if it is now 3. Set `t` to 0.
2. **Held:** when `t` passes 1500, send `02` and set `t` to 0. After that, whenever `t` passes 400, send `04` and set `t` to 0.
3. **Goes up before the long press:** send `10`, then `20`. If `c` is 0, set it to 1. The clock goes on, so the 300 ms run from press to press.
4. **Goes up after the long press:** send `08`, set `c` to 0, and make the next press count as late.

Each `20` also orders one beep of 2000 Hz, 50 ms on, 50 ms off, which cuts off any tone under way.

The original never clears `c` after a pause. After one double click, the second press of the next quick pair is reported as `80`, a triple click, and after that neither `40` nor `80` comes until a long press. The robot's programs use neither. So a copy clears `c` when a button goes down and `t` is 300 or more, before anything else in step 1.

How this is known: the maker's firmware file (address 0x0800F484, times at 0x0800F694 to 0x0800F6B0, beep at 0x0800F38C).

## Display

The display task draws a picture of 128 x 32 dots, sends all of it over the two wires that the motion sensor also uses, sleeps 500 ms and begins again. So a new picture comes about every 533 ms (inferred), not every 500. The task never asks whether a display is there. The table gives what the display must receive and how the picture is made up:

| Item | Value |
|---|---|
| Address | `3C` (7 bits); each command byte goes in a transfer of its own, `78 00 <byte>`; picture bytes in transfers of at most 24, `78 40 <bytes>` |
| Set-up, sent once | `AE`, `D5 80`, `A8 1F`, `D3 00`, `40`, `8D 14`, `20 00`, `A1`, `C8`, `DA 02`, `81 8F`, `D9 F1`, `DB 40`, `2E`, `A4`, `A6`, then `AF` |
| Picture | four rows of 8 dots; before each `10`, `00` and `B0` plus the row's number, then 128 bytes, the lowest bit uppermost |
| Direction | `A1` and `C8`: text begins at the display's column 127 and its scan runs backwards; the picture is not turned in memory |
| Font | U8g2's `u8g2_font_synchronizer_nbp_tf`: 7 dots from character to character, digits and capitals 6 dots high; [where to get its dots](#the-font) |
| Base lines | 9, 20 and 31 are the y values handed to U8g2's text function, x is 0. U8g2 draws above that line, so the undermost dots of capitals stand in rows 8, 19 and 30 (row 0 is at the top) |
| Line 1, line 2 | text of the computer; base line 9 and 20, from the left edge; at start `---.---.---.---` |
| Line 3 | base line 31: `BAT:`, the number, `mv`, without spaces, for example `BAT:11031mv`; nothing before the first battery report, and nothing while the voltage is 0 |

**The set-up is sent once**, about 3 ms after the display task has started, and never again. U8g2 asks for three waits of 100 ms and a pulse on a reset pin before it; the maker's program makes each wait 1 ms long and drives no such pin, because the module resets itself. So a display that is plugged in later, or loses its supply for a moment, stays dark until the board restarts. A copy sends the set-up again before every tenth redraw, about every 5 seconds. The commands do not disturb the picture, except that `AE` darkens it until `AF`, so leave `AE` out of the repeat (a proposal, not tried).

The picture is cleared in the program's memory before each drawing. The display's own memory is not cleared before `AF`, the last set-up byte, so it can show random dots until the first picture has been sent, some 35 ms later (inferred). A copy sends `AF` only after a whole picture has been sent, also in the repeat (a proposal, not tried).

[U8g2](../overview/references.md#olikraus-u8g2-source), the display library, cuts off what passes the right edge, leaves out a character that the font lacks without moving on, and ends a text at a byte `00` or `0A`. A copy with its own drawing should do the same.

**A text command** (function 0x0A) gives the line, the number of bytes and the bytes. For line 1 or 2 the text replaces the old one and shows at the next redraw; other lines are ignored. The original copies any number of bytes into a store of 24, so a text of 24 or more
overwrites other memory. A copy cuts at 23.

How this is known: the maker's firmware file (task at address 0x080106A0, set-up bytes at 0x08019539, start text at 0x08019A98, command at 0x080114B0, start of the display at 0x080150DC, its waits at 0x08015AC8 and 0x08015D74, end of a text at 0x08015760, test for 0 at 0x08010704).

### The font

The shape of each character comes from U8g2 and is not repeated here. Take the array `u8g2_font_synchronizer_nbp_tf` from the library's file `csrc/u8g2_fonts.c`, or link the library, which brings it along. The array is in U8g2's own compressed form, so the library's text function reads it as it is.

The font in the maker's firmware file is the same, byte for byte. It has 1804 bytes, not counting the zero that the C text adds at its end, and begins with `BE 00 02 02 03 03 03 04 04 07 07`. Its SHA-256 checksum is `25e7bc858bc31ed10dc6a8babb8e6631f19c9394441f7c0480631717ed013223`, so you can tell whether a newer edition of the library still has it.

No program of the robot reads the display. So any font of 7 dots or fewer from character to character works as well; only the look changes, and the test with `hello` below then has other dots. The font's author has terms of his own, which stand beside the array.

How this is known: the maker's firmware file (font at address 0x08018E04), compared with U8g2.

## Gamepad

The last device is one that you plug in. The board is the USB host of the gamepad's receiver, which means that it asks and the receiver answers. It turns the receiver's report into 7 bytes for the computer.

### Accepting the receiver

The USB set-up is the ordinary one for a device of the HID class (keyboards, gamepads and the like). When a device is plugged in:

1. Wait 200 ms, hold the bus in reset for 100 ms, wait another 100 ms. Then read the device's descriptors (its description of itself) and set its configuration, with the [requests in the order below](#requests-and-their-failures).
2. Look at the device's interfaces. The class of the **first** one must be HID (3); then use the first HID interface with subclass 0 among the first two, in practice interface 0. The original gives up a receiver whose first interface is of another class, or whose only HID interface has subclass 1 (boot device).
   Packet size and interval come from the first endpoint of the chosen interface. Go on only if the vendor is `2563` and the product `0526` or `0575` (hexadecimal).
3. Read the report descriptor (its content is not used). Send SET_IDLE with 50 units (value `3200`) and SET_PROTOCOL with value 1. A refusal of SET_IDLE is accepted. After a refusal of the report descriptor or of SET_PROTOCOL the original gives the device up until it is plugged in again; a copy may accept both.
4. Ask once for a report over the control pipe, the channel for set-up requests: GET_REPORT, type 1, number 0, with the report size named below. A refusal is accepted. The answer goes into the store and is **not** sent to the computer. All these requests name interface 0, whatever interface was chosen.

The file also sets up plain keyboards and mice but does nothing with them. It looks at the interface's protocol first, so a receiver that calls itself a keyboard (1) or a mouse (2) is useless even with the right number.

### Requests and their failures

A receiver can choose its way of working by what the host asks (seen on the other kind [below](#a-receiver-with-the-other-layout)). So a copy should send what the original sends, in the same order. Before the HID requests of step 3 these are:

| Request | Details |
|---|---|
| Device descriptor, twice | first 8 bytes, which give the size of control packets, then 18; both still at address 0 |
| SET_ADDRESS | 1; then wait 2 ms |
| Configuration descriptor, twice | first 9 bytes, then as many as it names, at most 512 |
| Text descriptors | maker, product and serial number, each only if the device descriptor names one; language `0409`, length 255; the texts are not used |
| SET_CONFIGURATION | the number that the configuration descriptor gives |
| SET_FEATURE | feature 1, waking the host, only if bit 5 of the configuration's attributes is set |

A request can meet three kinds of trouble, and the original treats each in its own way:

- **The device answers "not now" (NAK):** ask again, without a time limit. A copy should end after 500 ms and treat it like damage, because a device that never answers would otherwise hold its USB job.
- **No answer or a damaged one:** the packet is tried up to three times, then the whole request again, three times in all. After that the original begins anew with the wait of 200 ms and the reset, as often as needed.
- **A refusal (STALL):** that of a text or of SET_FEATURE is accepted. After one of a device or configuration descriptor everything begins anew, but the fourth such refusal ends it until the device is plugged in again. A refusal of SET_ADDRESS ends it at once, and SET_CONFIGURATION is asked again for ever; a copy may treat both like a refused descriptor.

If the port does not come to life within 1 second after the reset, the original begins anew as well, and gives up after the fourth time. A copy that begins anew should start at the first request.

### Asking for reports

Then ask the interrupt IN endpoint, the channel for small regular reports, every 50 ms, or at the interval it names if that is longer. If the receiver has no data or a transfer fails, nothing is sent, and the next question comes after another 50 ms, not earlier. After a stall, clear the endpoint and go on.

Each answer is taken as a report of up to 32 bytes. The original goes by the packet size that the endpoint's descriptor names, cut to 32, and not by the number of bytes that came. Its store is cleared only when a receiver is plugged in, so bytes missing from a short answer keep their last value,
and with an endpoint of 20 bytes or fewer byte 20 stays 0. A copy may clear the store before each answer; with reports of one length nobody can tell.

### From the report to the packet

If byte 20 of the report is `02`, nothing is sent. What the value probably means, and which receivers send this layout, is on [small devices](small-devices-integration.md#which-receiver-fits). No command puts the pad into another mode. Any other report becomes function 0x08; its bytes are counted from 0:

| Byte of the receiver's report | Meaning | Becomes |
|---|---|---|
| 1 and 3 | left and right stick, x, 0 to 255 | value less 128; right is positive |
| 2 and 4 | left and right stick, y, 0 to 255 | 127 less value; up is positive |
| 5, lower four bits | direction pad: 0 up, then clockwise to 7 up and left, 15 at rest | 15 less value; so 0 at rest |
| 6 | buttons, high byte | high byte of the button number |
| 7 | buttons, low byte | low byte of the button number |
| others | not used | |

A stick at rest reads 128 across and 127 up and down, and both give 0. No value can overflow. The packet holds buttons (2 bytes, low byte first), direction pad, left x, left y, right x, right y. Which bit is which button is on the
[reports page](../api/control-board-reports.md#gamepad-0x08).

Reports go out at every answer, changed or not, 20 a second; the examined board sent that many. When the receiver is unplugged or silent, **nothing is sent**, so the computer keeps the last state. A copy that shall behave like the original stays silent too.

One report of seven zeros when the receiver disappears would be better, because the robot's programs take it as "nothing touched". That is a proposal of this spec, not the original's behavior, so make it a switch in your program that is off at first. It does not end a walk ([walking](../api/walking.md)).

### A receiver with the other layout

The original serves only the layout above. But a receiver with the accepted number `2563:0575` exists that sends another one, and its owner has [published descriptors and recordings](../overview/references.md#hbiyik-hid-shanwan-source).
It is not the robot's receiver. If yours is of this kind, or if a copy shall serve both, you need the following.

**Tell the two apart by the report descriptor**, which the program reads anyway. The other kind has one of 137 bytes, and its reports are 27 bytes long. It has one HID interface (number 0, subclass 0, protocol 0) with the endpoints `83` (in) and `04` (out), each of 32 bytes, asked every 10 ms.
**Send it no GET_REPORT.** In a recording it did not answer this request, left the bus and came back with another number, `20BC:0055`, and with reports of a third layout. The original sends GET_REPORT, so such a receiver would probably fail on it twice over (inferred).

The table turns its report into the same packet. Bits are counted from 0, the lowest:

| Its report | Meaning | Becomes |
|---|---|---|
| byte 0, bits 0 to 7 | triangle, circle, cross, square, L1, R1, L2, R2 | `1000`, `0200`, `0100`, `0800`, `4000`, `8000`, `0001`, `0002` in the button number |
| byte 1, bits 0 to 4 | SELECT, START, left stick pressed, right stick pressed, MODE | `0004`, `0008`, `0020`, `0040`; MODE has no bit in the packet |
| byte 2, lower four bits | direction pad, counted as in the first layout | 15 less value |
| 3 and 5 | left and right stick, x | value less 128 |
| 4 and 6 | left and right stick, y; at rest 128, not 127 | 128 less value, at most 127 |

At rest it sent `00 00 0F 80 80 80 80` and byte 20 was `02`, so the original's test of byte 20 drops its reports. That up is the small number on the sticks was not recorded; it is the usual way (inferred).

How this is known: the maker's firmware file (class of the first interface at address 0x0800CB4E, choice of the interface at 0x0800AE0C, acceptance at 0x0800AED0, report size at 0x0800AF46, store cleared at 0x0800ABD8, plugging in at 0x0800C84C, its requests at 0x0800B88C and 0x0800CA90, their repeats at 0x0800B82E and 0x08006F0A, the HID requests at 0x0800A864, asking at 0x0800B1D8 and 0x0800B390, no data at 0x0800721A, conversion at 0x0800AB3C, packet at 0x0800A944). The direction pad's order is worked out from the library's codes. The robot's own receiver was not read, so its descriptors are not recorded. The other layout: descriptors, button names and USB recordings of the linked project; its conversion is worked out here and was not tried.

## Check your copy

These tests tell you whether the jobs above work. Do them on a bare board with no servo connected, after the [tests of the link and the servo bus](control-board-firmware-design.md#check-your-copy). The packets and times were worked out from the rules above, not observed on a board.

### Buzzer, light, display and buttons

These you can see and hear, but the exact times need a recording of the pins:

| Send, or do | Expect |
|---|---|
| `AA 55 02 08 6C 07 64 00 0A 00 01 00 75` (1900 Hz, 100 ms, 10 ms, once) | one tone of 120 ms at 1923 Hz, PA8 high 170 of every 520 microseconds |
| `AA 55 01 07 01 F4 01 F4 01 02 00 6F` (500 ms, 500 ms, twice) | light on 510 ms, off 510, on 480, then off |
| `AA 55 0A 07 01 05 68 65 6C 6C 6F 19` | line 1 reads `hello` within about half a second; its undermost dots stand in the ninth row from the top. The five characters take 35 columns, the last two of them blank, so the rightmost lit dot is the 33rd from the left |
| A display whose 5 V comes from a supply of its own, switched on two seconds after the board | from the original dark until the board restarts; from a copy the text comes by itself within about 6 seconds. Without hardware, let your stand-in for the display forget its settings after 2 seconds |
| K1 down for 0.1 s, twice, 0.2 s from press to press | `01`, `10`, `20`, then `01`, `40`, `10`, `20`; two beeps |
| K1 held 2.9 s | `01`; `02` 1.53 s later; `04` every 0.42 s, three times; `08` |
| The button job sees K1 down at 52 looks in a row, then up | `01`, `10`, `20`. With 53 looks it is `01`, `02`, `08`. A copy that sends `02` in the first case also tests the clock at a look that differs from the one before |

### Battery, motion sensor and gamepad

Most of these inputs are hard to set by hand, so hand the numbers to your code instead:

| Input | Expect |
|---|---|
| Converter results 1501 and 1245 | 11040 mV |
| Supply falls at once from 12000 to 9000 mV and stays there | the kept voltage passes 9600 after 1.6 s; the alarm is ordered 11.6 s after the fall, and again 10.05 s later |
| Sensor registers `35` to `40` hold `00 20 00 F0 01 00 00 FE 40 00 01 00` | 1 g, -0.5 g, 0.00012 g, -1, 0.125 and 0.00195 degrees per second: `AA 55 07 18 00 00 80 3F 00 00 00 BF 00 00 00 39 00 00 80 BF 00 00 00 3E 00 00 00 3B 15` |
| A made-up chip that starts with `80` in `4D` and `20` in `02`. For 15 ms after each `B0` it acknowledges nothing; after that `4D` is `80` again and `02` is `20` | a copy succeeds at the first attempt, with `02`, `03`, `04`, `06`, `08`, `09` at `70 16 26 71 03 80`. If it begins again and again, it takes a look at `4D` that is not acknowledged for a failure |
| The same chip, but it acknowledges everything, still shows the old `80` for 1 ms, and forgets what is written in the 15 ms | the same registers at the first attempt. A copy without the wait of 20 ms fails at every attempt, because bit 6 of `02` reads back as 0 |
| A bare board without the sensor chip, so that no transfer to it is acknowledged | no motion report; battery reports and replies come as before. On the sensor's wires a copy sends the address byte `D4` about once a second and nobody acknowledges it |
| The sensor's signal stops while the board runs | from the original no motion report any more; a copy begins a new set-up one second later |
| Receiver's report begins `01 80 7F 80 7F 0F 00 00` | `AA 55 08 07 00 00 00 00 00 00 00 8D` |
| Receiver's report begins `01 00 00 FF FF 01 40 08` | left x -128, left y 127, right x 127, right y -128, up and right, L1 and START: `AA 55 08 07 08 40 0E 80 7F 7F 80 E0` |
| The [other layout](#a-receiver-with-the-other-layout), if your copy serves it: `00 00 0F 80 80 80 80`, then `10 02 01 00 00 FF FF` | the packet of seven zeros; then left x -128, left y 127, right x 127, right y -127, up and right, L1 and START: `AA 55 08 07 08 40 0E 80 7F 7F 81 BE` |
| A receiver that has data only now and then, or a stand-in for your USB library that answers "no data" to nine questions of ten | one report for each question that brings data, never two within 50 ms |
| A receiver plugged in, with a recording of the USB lines or a stand-in that notes the requests | the requests in the [order given above](#requests-and-their-failures), then SET_IDLE, SET_PROTOCOL, GET_REPORT, then a question every 50 ms |

Which oddities of these jobs a copy must keep, and which faults it should correct, is on [what to copy, and what not](control-board-firmware-design.md#what-to-copy-and-what-not).

**Next:** [Small devices](small-devices-integration.md), to buy, mount and connect the devices that these jobs serve, or the [board driver program](board-driver-program.md), which receives their reports on the computer.

## Open questions

The gaps do not stop you from writing these jobs, but three of them can surprise you on real parts: how the display lies on the glass, what the gamepad's receiver really sends, and why the motion sensor once stayed silent.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Light and buzzer:** with the robot supported and its programs stopped, send the light packet and the buzzer packet of "Check your copy" and time both with a sound and video recording. The light settles whether the examined board reads the times as the library sends them.
- TODO(robot-on): **Display:** with the robot on, note whether the text on the display stands upright as seen from the front, and at which edge of the glass its cable leaves. Cover lines 1 and 2 in any picture.
- TODO(robot-on): **Gamepad:** plug the receiver into a Linux computer and save `lsusb -v` and 20 raw reports: at rest, each stick at each end, each direction, each button, and with the gamepad switched off. This settles the places in the report and what byte 20 means.
- TODO(robot-on): **Motion sensor:** record the control board's line from the moment of power-on for 5 seconds, on battery and on the USB cable alone, ten times each, and count how often no motion report comes and how often nothing comes at all.
- TODO(robot-on): **Buttons:** with the robot on a stand and its programs stopped, listen on the control board's line while someone clicks K1 once, double-clicks it, and holds it for 3 seconds, and compare events and times with "Check your copy".

</details>

## References

<!-- BEGIN GENERATED references -->
- [Sister board v1.2: IMU source project](https://drive.google.com/drive/folders/10YHbPCggtZNZQUWcW0gMFTe9HW6KREEw#rosrobotcontrollerm4_IMU.rar) ([details](../overview/references.md#maker-rrc-qmi8658-source))
- [STM32F407 data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf) ([details](../overview/references.md#st-stm32f407-data-sheet)): table 72
- [QMI8658A data sheet](https://www.qstcorp.com/upload/pdf/202512/13-52-25%20QMI8658A%20Datasheet%20Rev%20D.pdf) ([details](../overview/references.md#qst-qmi8658a-data-sheet)): section 6.3
- [U8g2](https://github.com/olikraus/u8g2) ([details](../overview/references.md#olikraus-u8g2-source))
- [ShanWan gamepad: report descriptors](https://github.com/hbiyik/hid-shanwan) ([details](../overview/references.md#hbiyik-hid-shanwan-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
