<!--
title: Network
description: "How to reach the robot over Wi-Fi or by cable -- its own hotspot, joining a home network, finding its address, what the network light shows, the network settings and the two ports for your own programs."
part: software
status: draft
order: 10
group: Run it and set it up
-->
# Network

The robot's network joins your computer or phone to the computer inside the robot. Logging in, the maker's phone app
and every program of yours that runs on another device depend on this link. As shipped, the robot opens a hotspot, which
is a Wi-Fi network of its own, but you can set it to join your network instead. At each start one of the maker's
programs sets up the network that is chosen, and a blue light on the robot shows how far it has come. Remember what
happens when joining your network fails: the robot opens its hotspot, so look for it there before you suspect a fault.

What the Wi-Fi program does is read from the maker's code on the examined robot, and the steps are from the maker's
manual. On the day of the reading that robot had joined a network. Changing the network, the
button and the way in by cable were not tried.

- **Before you change the network, [stop the walk](../api/walking.md#stop-the-robot),** because a change cuts your connection, and
  [a lost connection does not end a walk](../api/network-services.md#how-a-reading-reaches-your-device).
- **Do not press the button `KEY1` to try it out,** because it ends the network choice made in the phone app
  ([more](#go-back-to-the-hotspot)).

The drawing shows one start of the robot. It ends either in the hotspot or in your network, a failed attempt to join ends in
the hotspot too, and the light tells you which step has been reached.

```mermaid
flowchart TB
  start["Wi-Fi program starts<br/>light: 1 s on, 1 s off"]
  choice{"Which network<br/>is chosen?"}
  join["Robot tries to join<br/>your network<br/>light: flickers fast"]
  hotspot(["Robot's own hotspot<br/>light: 0.5 s on, 0.5 s off"])
  joined(["In your network<br/>light: stays on"])
  start --> choice
  choice -- "hotspot, as shipped" --> hotspot
  choice -- "your network" --> join
  join -- "link is up" --> joined
  join -- "fails" --> hotspot
```

## How the robot gets its network

Follow one start from the power switch to an address that you can use. The robot's computer runs Ubuntu. About ten seconds
after Ubuntu's kernel has started, the background service `wifi.service` runs the maker's Wi-Fi program, `wifi.py`. This program
looks up which network is chosen. The choice comes from the maker's phone app or, if none was made there, from the settings
file `wifi_conf.py`.

The program does not work the radio itself. It gives its orders to NetworkManager, the part of Ubuntu that manages
network connections. Whichever network is chosen, it first deletes the connections that NetworkManager has stored, and then
makes a new one.

If the hotspot is chosen, the robot opens it and always has the same address there. If the hotspot is not up after 20 seconds,
the program restarts NetworkManager and begins again. If your network is chosen, the program tries up to four times, five
seconds apart, to join it, and then waits up to 15 seconds for the link. If no link comes, it opens the hotspot instead.

Later in the start, two of the robot's other programs write the robot's address to
[the display](../hardware/display-and-controls.md#display) in the front plate, if one is fitted. With this address you log in
over SSH, the usual way to a command line on another computer.

In an existing network you can expect the first login about half a minute after the kernel has started. In eleven starts of the examined robot it succeeded after 22 to 33 seconds, and the robot may have been ready a little
earlier, because a login was tried only every few seconds. The start-up code before the kernel takes more time. In one restart, ordered while [another system than the maker's](../overview/as-examined.md#readings-under-another-system) was running, 44 seconds passed from the command to the login; the shutdown of that system and the start-up code are in this time. A login at that moment does not mean that the robot is ready: its programs
[come up later](startup.md#the-steps-in-order), and only then do the joints move. How long the robot's own hotspot takes was not measured.

This has three consequences:

- A connection that you set up yourself in NetworkManager is deleted at the next start of the program (inferred). Use the ways
  under [changing the network](#changing-the-network) instead.
- The robot's own programs do not wait for the Wi-Fi link (inferred), so a robot that you cannot reach may still be running and may move.
- The program does not manage the wired network socket. Which address the robot takes on a network cable is not known, because
  none was plugged in at the reading.

How this is known: Hiwonder's code (`/home/ubuntu/wifi_manager/wifi.py` on the robot, and for the display the two programs named
on [its page](../hardware/display-and-controls.md#when-the-text-changes)). The ten seconds were measured on 2026-12-29, and so were the [times to the first login](../evidence/2026-12-29-makers-system-after-restarts/README.md), with the computer on a supply of its own and the servos without power; one of
the eleven starts followed a cut of that supply, nine followed a failed trial of another kernel, mostly with a reset by a watchdog, and one was an ordered restart.

## Connect to the robot

Once the robot has its network, you can log in. You need a device with Wi-Fi and an SSH client. These steps change nothing
on the robot. No run of them on the examined robot is recorded.

1. **Switch the robot on and wait until its network is up.** Keep clear of the legs and the arm, because the robot
   [moves by itself during the start](startup.md#how-to-tell-that-the-robot-is-ready). Wait until the
   [network light](#what-the-network-light-shows) stays on, or flashes half a second on and half a second off.
2. **Join the same network as the robot.** The light tells you which one it is:
   - **Flashing: its own hotspot,** as shipped. Join the Wi-Fi network whose name begins with `WN`; the manual prints the password. The
     robot's address in this network is `192.168.149.1`. You have no internet access while you are in it.
   - **Lit without a break: your network.** Join it too, then [find the robot's address](#find-the-address-in-your-network).
3. **Log in** with the account that the manual names. Put its name and the robot's address into this command:

   ```sh
   ssh <user>@<address>
   ```

   Give the account's password, which the manual prints in the same section. You should then get a prompt of the robot's own
   Ubuntu. If there is no answer, check that your device is still in the same network as the robot. To leave, type `exit`.
4. **Go on in the container.** ROS 2, the system that the robot's programs run on, is not in this Ubuntu. Open
   [a shell in the container](container.md#getting-a-shell-with-ros-ready).

After the first login, take the first steps on [accounts and security](accounts-and-security.md) to protect the robot.

How this is known: Hiwonder's document, [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.3.2.2 for the
hotspot after switching on and its password, section 1.4.2.1 for its address and the account, and section 1.4.2.4 for the command line.

### Find the address in your network

In the hotspot the address is always the same, but in your own network you have to look it up. There are three places:

- **Your router.** Look in its list of connected devices. The computer's own name for itself is `jetauto`; whether a router shows that name was not checked.
- **The maker's phone app.** Press and hold the robot's icon.
- **The robot's display,** if one is fitted. The address is on the second line. The first line names the robot's own hotspot,
  also when the robot has joined your network, so do not take it for the network you must join.

The display can miss an address, because the robot writes to it only during the start. An address that the robot gets later than
about 100 seconds after the start of its programs is not shown. Use one of the other two places then.

How this is known: the name `jetauto` is measured. The app is from the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.3.3.4,
and the display from [Hiwonder's code](../overview/references.md#maker-code) (`src/driver/controller/controller/oled_show.py`).

### Connect without Wi-Fi

If you can use neither network, the manual describes a way in over a USB cable (not tried on the robot). By the manual the
cable goes to the computer's Type-C socket, and the robot has a fixed address on it. The address is in the
[manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.4.2.3. Look at the socket before you buy a
cable, because [the manual's figure draws another kind](../hardware/computer.md#the-manual-leaves-open-which-small-usb-socket-the-computer-has).

## What the network light shows

When you cannot reach the robot, look at this light first, because it needs no connection. It is the blue light `LED1` on the
[expansion board](../hardware/expansion-board.md#buttons-and-lights), the board on the computer's 40-pin header. The Wi-Fi
program drives it, so its pattern tells you how far that program has come and what to do next:

| Light | Meaning | What to do |
|---|---|---|
| Flashes very slowly, one second on and one second off | The program has just started and has not chosen yet | Wait |
| Flashes slowly, half a second on and half a second off | The hotspot is chosen | Join the network that begins with `WN` |
| Flickers fast | The robot is trying to join your network | Wait; if it fails, the hotspot follows |
| Stays on | It has joined your network | [Find its address](#find-the-address-in-your-network) |

The second row is also what you see after a failed attempt to join. So a robot that you set to your network and
that flashes slowly did not get in: see [when joining fails](#when-joining-fails). Do not confuse this light with the
[control board's own `LED1`](../hardware/display-and-controls.md#lights), which is blue too and says nothing about the network.

How this is known: Hiwonder's code (`/home/ubuntu/wifi_manager/wifi.py` on the robot). The
name of the light, and the rows for the hotspot and for the joined network, are also in the
[manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.3.2.2 and section 1.3.3.4. That the light is lit in a joined
network fits its pin, read on 2026-12-29.

## Changing the network

The hotspot gives no internet access. Put the robot into your own network when your device should reach the robot and the
internet at the same time. You can choose the network in the phone app or in the settings file. One rule decides between them:
**a network chosen in the phone app takes precedence** over the file, until the button `KEY1` is pressed. Both choices are
kept when the robot is switched off.

Do not choose the network in the network menu of the robot's desktop. The manual warns against it, and the Wi-Fi program
deletes stored connections [at its next start](#how-the-robot-gets-its-network).

How this is known: the rule is from Hiwonder's code, the warning from the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.4.2.2.

### Join your network with the phone app

This is the way without a command line. The maker calls it "LAN mode", and the steps are in the
[manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.3.3.4 (not tried on the robot). The network light
should flicker and then stay on. To undo it, [go back to the hotspot](#go-back-to-the-hotspot).

### Join your network by hand

Take this way when you do not use the app. You must be able to log in. No network may be chosen in the app, because the file
has no effect then. None of these steps was tried on the examined robot.

1. [Log in](#connect-to-the-robot) and open the settings file, `/home/ubuntu/wifi_manager/wifi_conf.py` on the computer. Write
   down its present values, because they are your way back.
2. Change the lines that the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.4.2.2 names. `WIFI_MODE` is the
   mode: 1 for the hotspot, 2 for your network. `WIFI_STA_SSID` is the name of your network.
3. Restart the Wi-Fi service, because your change takes effect only then. This ends a login over Wi-Fi:

   ```sh
   sudo systemctl restart wifi.service
   ```

4. Watch the light. It should flicker and then stay on. Join your network with your own device, and
   [find the robot's address](#find-the-address-in-your-network) there.

### When joining fails

If the light goes from flickering to slow flashing, the robot did not get into your network. This does not lock you out, because the
robot opens its hotspot instead (not tried on the robot). Join the hotspot, log in, correct the file and restart the service.
The program's log, `/home/ubuntu/wifi_manager/wifi.log` on the computer, shows what it did.

How to get back in when the robot is in neither network is not worked out yet. The manual's
[USB cable](#connect-without-wi-fi) is the only other way in that this page can name.

How this is known: Hiwonder's code (`wifi.py` on the robot).

### Go back to the hotspot

This brings back the state as shipped. How you do it depends on where you chose the network, and either way cuts your
connection over Wi-Fi. Neither was tried on the robot.

- **In the file:** set `WIFI_MODE` back to 1 and restart the service.
- **In the phone app:** press the button `KEY1` on the expansion board until it beeps. This ends the app's choice, and the robot
  sets the network up anew by the file.

Take care to press the right button, because `KEY2` on the same board [halts the computer](../hardware/expansion-board.md#buttons-and-lights) when it is held.

After `KEY1` the robot opens its hotspot only if the file says so (inferred). If you once set `WIFI_MODE` to 2 there by hand, the
robot joins that network again. Change the mode in the file then.

The manual says to hold the button until the blue light flashes, but by the code a press of about 0.1 seconds is
enough. **So do not press it to try it out,** also not as [the hardware test that the manual suggests](../hardware/expansion-board.md#the-button-test-in-the-manual-changes-the-network):
it ends the network choice made in the phone app, and you must set the network up again.

How this is known: Hiwonder's code (`/home/ubuntu/wifi_manager/button_scan.py` and `wifi.py` on the robot); no button was pressed. The instruction to hold it is
from the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.3.3.4.

## Listening ports

Once your device and the robot are in the same network, a program of yours connects to a port, the number that selects a
server on the robot. There are two for your use: 9090, the bridge for web clients, and 8080, the camera page. How to use
them is on [network services](../api/network-services.md). Read [hazards](../overview/hazards.md) before you use one that can
move the robot, because the bridge also passes on commands to walk.

How this is known: port 9090 is measured. Port 8080 is the default of the camera page's program, and the maker's launch file sets no other.

The table for records of ports is empty:

<!-- BEGIN GENERATED table file=data/software/ports.yaml columns=port,transport,service,purpose,moves_robot,login_required,known_by sort=port -->
_Not entered yet._
<!-- END GENERATED -->

## Connections the robot makes by itself

Ports are for calls to the robot, but the robot also calls out. One case is known: when it has internet access, Ubuntu's service
`systemd-timesyncd` [sets the clock from the network](systemd-services.md#stock-services-that-matter). Until then
[the clock is wrong](startup.md#the-clock-is-wrong-for-a-while-after-the-start). Which other outside servers the robot contacts
after power-on was not recorded.

The maker's voice and AI programs that use an online service do not start by themselves. What they send, and to whom, is on
[accounts and security](accounts-and-security.md#data-sent-to-outside-companies).

How this is known: the clock service is measured, and the voice and AI programs are from Hiwonder's code.

## Reference

### Network settings

This table tells what the lines of `wifi_conf.py` do. To join your network, look at `WIFI_MODE` and `WIFI_STA_SSID`. The others
have a value built into the program and may be missing in the file. Do not spend time on `WIFI_CHANNEL` and
`WIFI_FREQ_BAND`: they have no effect, because the program makes its hotspot without naming a radio channel.

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,effect,shipped_value,allowed_values where=subject:network,kind:file-entry sort=name -->
| Setting | Effect | Value as shipped | Allowed values |
|---|---|---|---|
| WIFI_AP_GATEWAY | The robot's address in its own hotspot. | 192.168.149.1 | an IPv4 address; the network has 254 places (/24) |
| WIFI_AP_SSID | The name of the robot's hotspot. | WN- and 8 characters of the computer's serial number | text; keep the beginning WN-, by which the maker's manual names the hotspot |
| WIFI_CHANNEL and WIFI_FREQ_BAND | None. NetworkManager chooses the band and channel of the hotspot. | 36, and a (the 5 GHz band) | does not apply |
| WIFI_LED | With False the program leaves the blue network light alone. | True | True, False |
| WIFI_MODE | Whether the robot opens a hotspot or joins your network. | 1 | 1: the robot's own hotspot. 2: join your network. Any other number: an error in the log, then the hotspot |
| WIFI_STA_SSID | The network that mode 2 joins. | does not apply | the name of your network |
| WIFI_TIMEOUT | How long mode 2 waits for the link after it asked to join, before the hotspot opens instead. | 15 | whole seconds |

- **WIFI_AP_SSID:** The display on the robot shows the name formed from the serial number even if another one is set here.
- **WIFI_MODE:** A comment in the program also describes a mode 3, a hotspot that shares the wired connection; there is no code for it.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

A change to any of them takes effect after `sudo systemctl restart wifi.service`, which ends a login over Wi-Fi. While a network chosen in the phone app
is in use, a change in this file has no effect. All other settings of the robot are on [configuration](configuration.md).

How this is known: Hiwonder's code. All of these settings, and the file, are the maker's own.

<details>
<summary>Where each network setting is set, which program reads it and which copy wins (8 rows)</summary>

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,set_in,read_by,other_copies,which_copy_wins,value_if_missing,known_by where=subject:network sort=name notes=no -->
| Setting | Set in | Read by | Other copies | Which copy wins | If it is missing | Known by |
|---|---|---|---|---|---|---|
| WIFI_AP_GATEWAY | built into wifi.py; may be set in /home/ubuntu/wifi_manager/wifi_conf.py on the computer | wifi.py | none | does not apply | The value as shipped is used. | Hiwonder's code |
| WIFI_AP_SSID | built into wifi.py; may be set in /home/ubuntu/wifi_manager/wifi_conf.py on the computer | wifi.py | none | does not apply | The value as shipped is formed. | Hiwonder's code |
| WIFI_CHANNEL and WIFI_FREQ_BAND | built into wifi.py; may be set in /home/ubuntu/wifi_manager/wifi_conf.py on the computer | nothing: the line of wifi.py that would use them is switched off | none | does not apply | Nothing changes. | Hiwonder's code |
| WIFI_LED | built into wifi.py; may be set in /home/ubuntu/wifi_manager/wifi_conf.py on the computer | wifi.py | none | does not apply | The value as shipped is used. | Hiwonder's code |
| WIFI_MODE | /home/ubuntu/wifi_manager/wifi_conf.py on the computer | wifi.py | a network chosen in the phone app | A network chosen in the phone app takes precedence until KEY1 is pressed. (Hiwonder's code) | 1, the hotspot | Hiwonder's code |
| WIFI_STA_SSID | /home/ubuntu/wifi_manager/wifi_conf.py on the computer | wifi.py | a network chosen in the phone app | A network chosen in the phone app takes precedence until KEY1 is pressed. (Hiwonder's code) | Joining fails, then the hotspot opens. | Hiwonder's code |
| WIFI_TIMEOUT | built into wifi.py; may be set in /home/ubuntu/wifi_manager/wifi_conf.py on the computer | wifi.py | none | does not apply | The value as shipped is used. | Hiwonder's code |
| wifi_conf.py | /home/ubuntu/wifi_manager/wifi_conf.py on the computer | wifi.py | a network chosen in the phone app | A network chosen in the phone app takes precedence until KEY1 is pressed. (Hiwonder's code) | The robot opens its hotspot. | measured |
<!-- END GENERATED -->

The row `wifi_conf.py` is the file as a whole. It holds the choice between hotspot and your network, and the names of both.

</details>

**Next:** [operations](operations.md) for what you do once you are logged in, from stopping the programs to switching off, or
[network services](../api/network-services.md) to read the robot's data from your own device.

## Open questions

The gaps matter most when something goes wrong. It is not known how to get in when the robot is in neither network, nor which
address it takes on a network cable. So change the network only while you can see the robot's light and reach its button,
because these need no connection.
Unknown values of the Wi-Fi settings are listed on [configuration](configuration.md#open-questions).

<details>
<summary>Still to be entered on this page</summary>

- TODO(saved-files): **Changing the network:** enter how to get back in when the robot joins neither network (screen and keyboard, cable, storage card).
- TODO(robot-on): **Changing the network:** plug a network cable into the computer and enter which address the robot takes on it.
- TODO(robot-on): **Changing the network:** test the commands that show the mode, the address and the signal strength now in use.
- TODO(robot-on): **Changing the network:** measure the time from the power switch until the robot can be reached, in each mode. From the kernel's start it is 22 to 33 seconds in an existing network; the time before the kernel and the hotspot are missing.
- TODO(robot-on): **Connect to the robot:** test from a second computer that the robot's topics are visible and that a picture arrives; enter the rate.
- TODO(robot-on): **Connections the robot makes by itself:** record which outside servers the robot contacts after power-on with nothing else started, for example for the time or for updates; name the program and how to switch it off.
- TODO(robot-on): **Connections the robot makes by itself:** whether the phone app itself contacts outside servers.
- TODO(ask-maker): whether the network set-up is the same in the editions with another computer.
- TODO(robot-on): **Connect to the robot:** check that a router shows the computer's name, try the cable connection of the manual's section 1.4.2.3, and say whether the robot announces a name on the network.
- TODO(robot-on): **Changing the network:** try the button `KEY1` after a mode was set by hand in the settings file, and enter which mode the robot takes.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - section 1.3.2.2
  - section 1.3.3.4
  - section 1.4.2.3
  - section 1.3.2.2 and section 1.3.3.4
  - section 1.4.2.2

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
