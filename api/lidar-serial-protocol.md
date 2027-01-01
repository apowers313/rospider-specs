<!--
title: Lidar serial protocol
description: "The packets the lidar sends -- link settings, packet layout, checksum and point angles with code, checked on the example in the manufacturer's manual."
part: api
status: draft
order: 14
group: Serial protocols and network
-->
# Lidar serial protocol

The lidar's serial protocol carries every distance that the [lidar](../hardware/lidar.md) measures to the computer, in small packets of 12 points. A point is one distance in one direction.
Mapping, navigation and your own programs all work with scans that began as these bytes. On the computer the lidar driver (node `/LD19`; a node is a running
ROS 2 program) reads them and publishes one scan for each turn of the lidar's head. So most programs never need this page: take the scans from
[sensor interfaces](sensor-interfaces.md#lidar). You need the bytes to read the lidar without ROS 2, or to find out why scans are missing. Remember that the lidar only talks: it sends as
long as it runs and takes no commands on this line.

This page rests on the manual of the lidar's manufacturer, LDROBOT, for its model LD19, on the source of the driver, and on 10 seconds of raw bytes of the examined lidar.
[Which model it is](../hardware/lidar.md#which-lidar-it-is) is not settled, because its [number of points](#timing) does not fit an LD19. The layout fits it all the same: all 4160 packets of the recording had the header, the length and the checksum of the manual.

The drawing shows one packet: only the first and the last angle are sent, each of the 12 points takes three bytes, and the last byte is a checksum over all 46 before it, the header included.

![One lidar packet of 47 bytes: header, ver_len, speed, start angle, twelve points, end angle, time and checksum, with a bracket over the bytes that the checksum covers](../images/lidar-serial-protocol/packet-bytes.svg)

## How one packet becomes twelve points

Follow the packet in the drawing. It is a made-up test packet, not one captured from the robot, and its bytes are written in hexadecimal. The lidar's head turns and measures, and the lidar sends its points
12 at a time. The first byte, `54`, says that a packet begins. The second, `2C`, says that it is a measurement packet with 12 points.

Then come the speed of the head and the angle of the first point. A number of two bytes is sent lowest byte first, so `10 0E` is 0x0E10, or 3600 degrees a second. That is ten turns a second.
Angles are in hundredths of a degree, so `3C 8C` is 359.00 degrees. That is just before the front, because the lidar counts its angles clockwise from there.

Now the points follow, three bytes each. `E8 03` is a distance of 1000 mm, and `C8` is a strength of the returned light of 200. After the twelfth point comes its angle, `B4 02`, or 6.92 degrees.
The ten angles between are not sent. The receiver spreads them evenly: from 359.00 across the front to 6.92 are 7.92 degrees in 11 steps, so 0.72 degrees each.

The last three bytes are the lidar's clock, `D2 04` or 1234 ms, and the checksum, `EE`. The driver works out the checksum for itself. If the two agree, it adds the 12 points to a list, and when the
angle passes the front, a turn is complete and becomes a scan.

This has three consequences:

- **A packet is never a whole scan.** One turn takes about 40 of them, so your program has to collect them.
- **A packet can pass 360 degrees,** as this one does. Allow for that when you work out the step between two points.
- **The two directions of counting differ.** The lidar counts clockwise; a scan in ROS 2 counts to the left, because the driver turns the order round. Without that your picture of the room is mirrored.

How this is known: the part maker's document, [LD19 development manual](../overview/references.md#ldrobot-ld19-development-manual) sections 3 and 4, and the source of the
[LDROBOT lidar driver](../overview/references.md#ldrobot-ldlidar-ros2-source). The number of packets in a turn is worked out from [those in a second](#timing).
That the examined lidar counts clockwise from about straight ahead was measured on 2026-12-31 ([mounting and scan direction](../hardware/lidar.md#mounting-and-scan-direction)).

## Link settings

To receive such a packet, a program opens the serial port with the settings in this table. On the robot the lidar driver does so, inside the Docker container (the closed-off system in which ROS 2 runs).

<!-- BEGIN GENERATED table file=data/hardware/buses.yaml columns=name,speed_bps,settings,voltage_mv,host_device where=page:api/lidar-serial-protocol.md -->
| Bus | Speed (bit/s) | Settings | Signal level (mV) | Device on the computer |
|---|---|---|---|---|
| lidar serial link | 230400 (measured) | 8 data bits, no parity, 1 stop bit, no flow control; the lidar only sends (part maker's document) | 3300 (part maker's document) | /dev/lidar, a link to /dev/ttyTHS1 |

- **lidar serial link:** The link works at these settings: scans arrived about 10 times a second on 2026-12-29. NVIDIA's data sheet warns that this processor's receiver tolerates little error in the speed when a sender uses only 1 stop bit, as the lidar does. No loss was seen: a lost packet leaves 12 readings out of its turn, and all 4443 scans of 2026-12-28 held 501 to 506. On 2026-12-30, read by another system than the maker's, 10 seconds of raw bytes held 4160 packets without a gap or a wrong checksum, and the port had counted 1 byte with a wrong stop bit and 2 breaks in 255296 bytes. The same counters showed that the computer had sent nothing on this port since its start, so the lidar needs no order to keep sending, and most likely none to begin (inferred). The packets fill about 85 percent of the line.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

A [rule on the robot's computer](../software/configuration.md#stable-device-names) makes the name `/dev/lidar`, so do not expect it elsewhere. The speed and the other settings belong to the lidar, so they stay the same if you
connect it to another computer. You cannot change the turning speed over this line, because [a separate wire](../hardware/lidar.md#connector-and-cable) sets it.

**Before you open the port yourself on the robot,** [stop the robot's programs](../software/operations.md#stop-the-robots-programs), and support the robot as told there. Otherwise two programs read the port and take bytes from each other,
because the driver does not lock it. Keep the robot supported afterward too, because the legs and the arm move when you [start the programs again](../software/operations.md#start-the-robots-programs-again).
With the maker's programs on the robot this was not tried. On another system, a program of a few lines read the port on the examined robot: it opened `/dev/ttyTHS1`, set raw input and 230400 bit/s, and packets came at once. The lidar needs no request: the port's counters showed that the computer had received 255296 bytes and sent none. A cable for it therefore works without a wire for the other direction.

How this is known: the port and the rate of the scans were measured on the examined robot, the speed of the line by reading the raw bytes on 2026-12-30 ([first-listening.txt](../evidence/2026-12-30-lidar-raw-bytes/first-listening.txt), with the program), and the rest from the
[LD19 development manual](../overview/references.md#ldrobot-ld19-development-manual) section 2. That the driver does not lock the port was read in its source.

## Packet layout

Once the bytes arrive, this table tells what each one means. The manual describes no other kind of packet, and every packet is 47 bytes long. In the offsets, `n` is the number of the point, from 0 to 11.
A `uint8` is one byte, and a `uint16` is two bytes, lowest first. Multiply the two angles by 0.01 to get degrees. Every other number is sent in the unit of its row.

<!-- BEGIN GENERATED table file=data/api/packet-fields.yaml columns=offset_bytes,field,type,unit,meaning where=protocol:lidar,packet:frame sort=order notes=no -->
| Offset (bytes) | Field | Type | Unit | Meaning |
|---|---|---|---|---|
| 0 | header | uint8 | none | Marks the beginning of a packet. |
| 1 | ver_len | uint8 | none | Packet type in the upper three bits, always 1, and number of points in the lower five, always 12. |
| 2 | speed | uint16 | degrees per second | How fast the head turns. |
| 4 | start_angle | uint16 | degrees | Angle of the first point of the packet. |
| 6 + 3 x n, n from 0 to 11 | distance | uint16 | mm | Distance of the point. |
| 8 + 3 x n, n from 0 to 11 | intensity | uint8 | none | Strength of the reflected light; higher is stronger. |
| 42 | end_angle | uint16 | degrees | Angle of the last point; the others lie evenly between the first and the last. |
| 44 | timestamp | uint16 | ms | Time of the packet by the clock of the lidar. |
| 46 | crc8 | uint8 | none | CRC-8 over all 46 bytes before it, the header included. |
<!-- END GENERATED -->

A receiver finds the beginning of a packet by the first two bytes together, 0x54 and 0x2C. Do not trust 0x54 alone, because a distance or a strength can have the same value.

A distance of 0 is not a wall right in front of the lidar. The driver takes distance 0 with intensity 0 for "no reading", so do the same. The manual does not say so, but the examined lidar does it:
of 49920 points 1839 had distance 0, all of them with intensity 0, and no point with a distance had intensity 0.

How this is known: the part maker's document, [LD19 development manual](../overview/references.md#ldrobot-ld19-development-manual) section 3, for any LD19; the zeros from the driver's source and from [counts.csv](../evidence/2026-12-30-lidar-raw-bytes/counts.csv), 10 seconds at rest on 2026-12-30. Sizes, allowed values and scales are in the
[reference](#every-field-in-full).

## Checksum

Two matching bytes can still turn up by chance in the middle of a packet, so only the checksum tells whether a packet is whole. It is a CRC-8, a remainder worked out over every byte before it, the start byte included.
The polynomial is 0x4D, the highest bit goes first, the start value is 0, and nothing is inverted at the end.

The function `crc8` below works it out. The function `points` takes one packet of 47 bytes, returns `None` if the packet is damaged, and otherwise returns angle, distance and intensity of its 12 points. Both only calculate, so you can try them on any computer. Both give the right result for the [captured packet](#one-captured-packet).

```python
import struct

def crc8(data):
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ (0x4D if crc & 0x80 else 0)) & 0xFF
    return crc

def points(packet):
    """(angle in degrees, distance in mm, intensity) of the 12 points of one 47-byte packet."""
    if len(packet) != 47 or packet[:2] != b"\x54\x2C" or crc8(packet[:-1]) != packet[-1]:
        return None
    speed, start = struct.unpack_from("<HH", packet, 2)
    end, milliseconds = struct.unpack_from("<HH", packet, 42)
    step = (end - start) % 36000 / 11  # the remainder covers a packet that passes 360 degrees
    return [((start + step * i) / 100 % 360, *struct.unpack_from("<HB", packet, 6 + 3 * i))
            for i in range(12)]
```

To check your copy, feed it the packet in the drawing. All its 47 bytes are on [lidar driver](../rebuild/lidar-and-camera-lidar-driver.md#test-1-single-packets) as packet A, and `bytes.fromhex` turns that line into bytes. The first point must come out at 359.00 degrees, 1000 mm, intensity 200, and the last at
6.92 degrees, 1110 mm, intensity 211. Then feed it the [packet of the examined lidar](#one-captured-packet), which gives 127.42 degrees, 33 mm, intensity 125 first, and 135.28 degrees, 45 mm, intensity 67 last.

You need nothing more. If you have the manual at hand, it has an example packet of its own in section 3.3, whose bytes are not repeated here. For that one the code gives a first point at 324.27 degrees, 224 mm, intensity 228, and a last one at 334.70 degrees, 192 mm, intensity 229. **Do not be misled by the manual's own explanation
of that example:** the values it prints for the last point do not match its bytes.

How this is known: the [LD19 development manual](../overview/references.md#ldrobot-ld19-development-manual) section 3.3. The code gives the same result as the manual's table for every byte value, and the right checksum for its example packet.

## Timing

With single packets understood, the next question is how many to expect, for example to notice that some are missing. The table sets the figures for an LD19 beside those of the examined lidar.

| Quantity | LD19, by its manual | Examined lidar |
|---|---|---|
| Points in a second | 4500 | 4995 |
| Turns in a second | 10 | 9.9 |
| Points in a turn | 450 (inferred) | 504 (499 to 510) |
| Packets in a second | 375 (inferred) | 416 |
| Bytes in a second | 17600 (inferred) | 19600 |
| Up to speed after power-on | within 3 s | not measured |

The two columns do not agree on the points. That is one reason to doubt that the lidar is an LD19; the other is that the maker's product page names a different model. So never count on a fixed number of points or
packets in a turn. Watch for the angle that passes the front instead.

**Lost packets show in the number of readings.** A scan has as many readings as the turn had points, so a packet that is lost or damaged leaves 12 of them out. On the examined robot none was lost: 4443 scans, about 187000 packets, held 501 to 506 readings each. If some of your scans hold 12 or 24 readings fewer than the rest, look at the cable and the serial port.
In the raw bytes none was lost either: 4160 packets followed each other without a gap or a wrong checksum. The line is about 85 percent full, so a slower speed would not carry the data, and a program that looks at the port too seldom loses bytes.

For the time of a packet use the field `timestamp`, but mind that it starts again from 0 after 30000 ms, so every half minute. The rate of finished scans is on [ROS 2 topics](ros2-topics.md#sensors-and-position), and
all figures that the manufacturer states are on [lidar](../hardware/lidar.md#specified-performance).

How this is known: the second column from the [LD19 development manual](../overview/references.md#ldrobot-ld19-development-manual) section 1, the time stamp from its [description of the fields](#every-field-in-full). The third column was measured on 2026-12-30 and 2026-12-31 with [another system than the maker's](../overview/as-examined.md#readings-under-another-system) on the computer: points, packets and bytes in
[counts.csv](../evidence/2026-12-30-lidar-raw-bytes/counts.csv), by the lidar's own clock, and turns in [turns.csv](../evidence/2026-12-31-lidar-turns-and-own-body/turns.csv). The 4443 scans are the recordings of 2026-12-28; that no packet was lost is worked out from their numbers of readings (inferred).

## What the driver does with bad or missing packets

If fewer readings arrive than these figures lead you to expect, the driver may have dropped them. It can drop a whole packet or single points, and if nothing comes at all it can give up.

**A whole packet is dropped without a message** if its checksum is wrong. The driver then looks for the next start byte. The first good packet after the start is lost too, because the driver uses it only to set its clock.

**A packet with a right checksum is dropped** if its first and last angle lie further apart than the turning speed allows. In whole degrees, `(end // 100 - start // 100) mod 360` must not be above
`speed x 12 / 4500 x 1.5`, which is 14.4 at 3600 degrees a second. This rule drops even the manual's own example packet, which spans 10 degrees at 2152 degrees a second, where 8.6 are allowed. So do not test a driver with that packet.

**Single points can be lost from a good packet.** A point with distance 0 and intensity 0 becomes `NaN` ("not a number") in the scan. Nearer than 5 m the driver also groups neighboring points and judges each group by its mean intensity.
A group of one or two points becomes `NaN` if that mean is below 220, and a group of up to 15 points if it is 15 or less. Thin or dark objects nearby can therefore be missing from the scan.

**Silence on the line can end the driver, but only at its start.** If no packet with a right checksum comes within 3 s of the start, it prints an error and ends. If later no turn is finished for 1.5 s, it prints an error ten times a second and goes on waiting.
To find out on the robot whether scans arrive, and what to do if they do not, see [check that it works](../hardware/lidar.md#check-that-it-works).

If you compare your own angles with a scan, expect a small difference. The driver works out one eleventh of the span in whole hundredths of a degree and drops the rest, so its last point can lie up to 0.1 degrees before the
end angle of the packet. How points become a scan, with every rule and with test packets, is on [lidar driver](../rebuild/lidar-and-camera-lidar-driver.md#from-packets-to-a-turn).

How this is known: read in the source of the [LDROBOT lidar driver](../overview/references.md#ldrobot-ldlidar-ros2-source), files `lipkg.cpp`, `tofbf.cpp` and `demo.cpp`. None of it was provoked on the robot.

## Reference

The complete tables follow, for looking up one value, and then the documents behind this page.

### Every field in full

This is the packet of [packet layout](#packet-layout) once more, with the size, the allowed values and the scale of each field. The fields come from the manual of the LD19; how a missing reading looks was measured.

<details>
<summary>The 9 fields of a packet: size, scale, values, checksum</summary>

<!-- BEGIN GENERATED table file=data/api/packet-fields.yaml columns=offset_bytes,field,size_bytes,scale,allowed,in_checksum,known_by where=protocol:lidar,packet:frame sort=order -->
| Offset (bytes) | Field | Size (bytes) | Scale | Values | Covered by checksum | Known by |
|---|---|---|---|---|---|---|
| 0 | header | 1 | none | 0x54 | yes | part maker's document |
| 1 | ver_len | 1 | none | 0x2C | yes | part maker's document |
| 2 | speed | 2 | none | about 3600 at 10 turns per second | yes | part maker's document |
| 4 | start_angle | 2 | 0.01 | 0 to 360 | yes | part maker's document |
| 6 + 3 x n, n from 0 to 11 | distance | 2 for each of 12 points | none | 0 together with intensity 0: no reading (measured) | yes | part maker's document |
| 8 + 3 x n, n from 0 to 11 | intensity | 1 for each of 12 points | none | 0 to 255; about 200 for a white object within 6 m | yes | part maker's document |
| 42 | end_angle | 2 | 0.01 | 0 to 360 | yes | part maker's document |
| 44 | timestamp | 2 | none | 0 to 30000, then again from 0 | yes | part maker's document |
| 46 | crc8 | 1 | none | does not apply | no | part maker's document |

- **0; 1; 2; 4; 6 + 3 x n, n from 0 to 11; 8 + 3 x n, n from 0 to 11; 42; 44; 46:** Applies to: any LD19; the packets of the examined lidar fit too, although its label has not been read
<!-- END GENERATED -->

</details>

### One captured packet

This packet came from the examined lidar on 2026-12-30, while the robot was at rest. Use it to test a decoder on real bytes. Its 12 points lie only 33 to 45 mm away, to the right behind the lidar, so they show [the robot itself](../hardware/lidar.md#which-directions-the-robot-hides-from-itself).

```text
54 2C F5 0D C6 31 21 00 7D 21 00 7D 22 00 7C 24 00 79 26 00 72 27 00 6B 28 00 64 29 00 5D 29 00 55 2A 00 4E 2B 00 48 2D 00 43 D8 34 09 3F 23
```

The table takes it apart. Distances and intensities stand there in the order of the points.

<!-- BEGIN GENERATED table file=data/api/packet-fields.yaml columns=field,example_bytes,example_value where=protocol:lidar,packet:frame sort=order notes=no -->
| Field | Example bytes | Example value |
|---|---|---|
| header | 54 (measured) | start of a packet (measured) |
| ver_len | 2C (measured) | measurement packet with 12 points (measured) |
| speed | F5 0D (measured) | 3573 degrees per second, 9.93 turns a second (measured) |
| start_angle | C6 31 (measured) | 127.42 degrees (measured) |
| distance | 21 00, 21 00, 22 00, 24 00, 26 00, 27 00, 28 00, 29 00, 29 00, 2A 00, 2B 00, 2D 00 (measured) | 33, 33, 34, 36, 38, 39, 40, 41, 41, 42, 43, 45 mm (measured) |
| intensity | 7D, 7D, 7C, 79, 72, 6B, 64, 5D, 55, 4E, 48, 43 (measured) | 125, 125, 124, 121, 114, 107, 100, 93, 85, 78, 72, 67 (measured) |
| end_angle | D8 34 (measured) | 135.28 degrees (measured) |
| timestamp | 09 3F (measured) | 16137 ms (measured) |
| crc8 | 23 (measured) | 0x23, right for the 46 bytes before it (measured) |
<!-- END GENERATED -->

How this is known: measured, [first-listening.txt](../evidence/2026-12-30-lidar-raw-bytes/first-listening.txt), with another system than the maker's on the computer. The checksum was worked out again with the code above.

### The port seen from the container

The driver runs in the Docker container. The port has the same name there as outside (inferred), because the container is given the computer's whole `/dev` folder. This table adds which serial port of the computer's processor the line uses.

<details>
<summary>Device in the container, and port of the processor</summary>

<!-- BEGIN GENERATED table file=data/hardware/buses.yaml columns=name,container_device,opened_by,controller,controller_port,known_by where=page:api/lidar-serial-protocol.md notes=no -->
| Bus | Device in the container | Opened by | Run by | Port of that chip | Known by |
|---|---|---|---|---|---|
| lidar serial link | /dev/lidar (inferred) | the lidar driver (ROS 2 node `/LD19`) in the container (Hiwonder's code) | computer module, Tegra X1 processor | UART_2 (inferred) | measured |
<!-- END GENERATED -->

</details>

### Documents and origin

The lidar, its protocol and its driver are ready-made products, not the maker's own; their rows are on [components](../hardware/components.md) and [software stack](../software/software-stack.md).

- [LD19 development manual](../overview/references.md#ldrobot-ld19-development-manual): the full description of the protocol, in section 3
- [LD19 data sheet](../overview/references.md#ldrobot-ld19-data-sheet), in Chinese: electrical and optical figures
- [LDROBOT lidar driver](../overview/references.md#ldrobot-ldlidar-ros2-source): the manufacturer's ROS 2 driver, which the robot runs with one change that has no effect here: the port name in a launch file that the robot does not use
- [Known problems](../overview/known-problems.md): among them the two lidar models that the maker's sources name

**Next:** [network services](network-services.md), for the way out of the robot to devices without ROS 2, or [lidar driver](../rebuild/lidar-and-camera-lidar-driver.md), to turn packets into scans in a program of your own.

## Open questions

Layout, checksum and the number of packets are settled for the examined lidar. Still open are how long it needs after power-on, and whether the other possible models send different packets.

<details>
<summary>Still to be entered on this page</summary>

- TODO(part-document): if the possible models differ in their packets, enter each difference with the model it applies to.
- TODO(robot-on): **Timing:** measure how long after power-on the lidar sends its first packet and reaches its speed.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/peripherals/launch/include/ld19.launch.py port_baudrate
  - src/peripherals/launch/include/ld19.launch.py port_name
- [Jetson Nano header pinout](https://jetsonhacks.com/nvidia-jetson-nano-j41-header-pinout/) ([details](../overview/references.md#jetsonhacks-jetson-nano-header-pinout))
- [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) ([details](../overview/references.md#ldrobot-ld19-development-manual))

  <details>
  <summary>7 places cited</summary>

  - sections 3 and 4
  - section 2
  - section 3
  - section 3.3
  - section 1
  - section 3.1
  - section 3.2

  </details>

- [LD19 data sheet](https://ws.dfrobot.com.cn/Fi2C_5ICX6v1yCkN1mJls6WYbLvt) ([details](../overview/references.md#ldrobot-ld19-data-sheet))
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
