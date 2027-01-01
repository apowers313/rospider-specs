<!--
title: Systemd services
description: "The background services on the computer -- what each one carries, which you can stop, the commands to control them, the stock ones that matter, and the ones that do nothing here."
part: software
status: draft
order: 5
group: From power-on to the last program
-->
# Systemd services

The computer's background services start the robot's programs and its network at power-on, without anybody logging in. A service is a program that systemd, the part of
Linux that starts and watches background programs, runs by itself. Walking, the arm, the hotspot and your login all depend on one. The services run on the
computer's own Ubuntu. The [robot's programs](../api/ros2-nodes.md) and ROS 2, the system that connects them, run one level further in, inside [the container](container.md), a second Linux system
that a service keeps running. So look up what a service carries before you stop it, because the wrong one costs you the robot's motion or your way in.

This page rests on the service files and the list of services read on the examined robot. What stopping a service does was worked out from its program. The one effect that was
tried is that a stop of `button_scan.service` frees the control board's port, so every "safe to stop" here is inferred.

One hazard comes with `start_app_node.service`, because starting or restarting it runs a launch file, a list of ROS 2 programs that start together:

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

The drawing shows what hangs on which service. Motion hangs on the chain at the left and your login on the one at the right. Neither needs the
other, so a robot that you cannot reach may still move.

```mermaid
flowchart TB
  app["start_app_node<br/>.service"] -- "restarts" --> docker["docker.service"]
  docker -- "runs" --> programs["Container with the<br/>robot's programs"]
  app -- "starts them" --> programs
  programs -- "commands" --> board["Control board<br/>and servos"]
  buttons["Two buttons"] -- "pressed" --> scan["button_scan<br/>.service"]
  scan -- "beep" --> board
  wifi["wifi.service"] -- "orders" --> nm["NetworkManager<br/>.service"]
  nm -- "makes" --> net["Hotspot or<br/>your network"]
  net -- "carries" --> ssh["ssh.service:<br/>your login"]
  net -- "carries" --> phone["find_device.service,<br/>remote.service:<br/>the phone app"]
```

## How a service starts, runs and ends

Follow `start_app_node.service`, the one that starts the robot's programs. systemd calls everything it manages a unit, and each unit has a unit file: a short text that names the
program to run, the units to wait for, and what to do when the program ends. This unit is enabled, which means that systemd starts it at every power-on.

Its file says to start after `NetworkManager.service`. That sets only the order; it does not wait for a working network. About ten seconds after the Linux kernel, systemd runs the maker's script
`start_node.sh`. The script restarts Docker, the program that runs the container, and the container with it. Then it starts the robot's programs inside. It stays there as long as they run, so systemd shows
the service as active.

The unit file throws away what the script prints, so systemd's record of messages, the journal, holds nothing from the robot's programs. When they end, the script ends, and so does the service.
The unit file asks for no restart, so nothing brings them back.

Not every service is left to end like this. `button_scan.service` watches the two buttons of the [expansion board](../hardware/expansion-board.md), the board on the computer's 40-pin header. systemd starts it again 5 seconds
after it ends, and does the same for the two services of the phone app, `find_device.service` and `remote.service`. `wifi.service`, which sets up the network, is not started again.

This has three consequences:

- Stopping and disabling are two things. A stopped service returns at the next power-on; a disabled one goes on running until you stop it or switch the robot off.
- "Active" says only that the program is there, not that the robot works. For that, [ask for the list of ROS 2 programs](startup.md#how-to-tell-that-the-robot-is-ready).
- The maker's stop script ends the programs inside the container. So `start_app_node.service` ends with them (inferred), and the other services on the computer go on.

How this is known: measured on 2026-12-29 (the unit files and the script on the robot, and the [times of the start](startup.md#the-steps-in-order)). The whole chain is told on [start-up](startup.md#what-starts-what).

## The maker's services

The service you just followed is one of six that the maker added. Five run whenever the robot is switched on, and the sixth runs only once. Look up here what you lose without each. "Safe" means that no joint moves or goes limp, and that you keep motion
control, your network login and the stored settings.

<!-- BEGIN GENERATED table file=data/software/systemd-units.yaml columns=unit,purpose,safe_to_stop,stops_working where=group:maker notes=no -->
| Unit | Purpose | Safe to stop | What stops working without it |
|---|---|---|---|
| start_app_node.service | Starts the robot's programs: it runs the maker's start script, which starts Docker again and then the ROS 2 launch file in the container. | no (inferred) | Walking, the arm, all sensors in ROS, the phone app's modes and the gamepad. |
| wifi.service | Opens the robot's hotspot or joins your network at power-on, and drives the blue network light. | yes (inferred) | The network light; if it is stopped before the network is up, the hotspot or the connection to your network. |
| button_scan.service | Watches the two buttons of the expansion board: one goes back to the hotspot, the other halts the computer. | yes (inferred) | Both buttons. |
| find_device.service | Lets the maker's phone app find the robot in the network. | yes (inferred) | The phone app no longer finds the robot. |
| remote.service | Lets the phone app choose the robot's network. | yes (inferred) | Choosing the robot's network with the phone app; changing it by hand still works. |
| expand_rootfs.service | At the first start of a freshly written image, makes the system partition fill the memory card, then switches itself off and restarts the computer. | no (inferred) | Nothing after the first start. |
<!-- END GENERATED -->

Only the first row carries the robot's motion. The other services are there for the network, the buttons and the phone app, so a robot without them should still walk (inferred).

The first row says what is missing if the service has not run. It does not say that stopping the service stops the robot. The programs should go on running in the container, because
[Docker does not pass the end on to them](../rebuild/start-up-chain.md#what-a-stop-of-the-unit-ends) (inferred, not tried on the robot). To stop them, use the maker's stop script; the steps are on
[operations](operations.md#stop-the-robots-programs).

Leave `expand_rootfs.service` alone. It rewrites the partition table of the memory card at [the first start](storage-and-boot.md#the-first-start), which must not be interrupted, and has nothing to do afterward.

The exchange between the phone app and the robot is outside what this spec describes.

What the program behind each service does is on [scripts](scripts.md#what-each-script-does). To write the services again, read [the start-up chain](../rebuild/start-up-chain.md).

How this is known: the services and their settings are measured. That `expand_rootfs.service` runs only once is inferred from its script and from its state, disabled, on the examined robot.

## Commands to inspect and control a service

Once you know what a service carries, these ordinary systemd commands let you look at it and change it. Type them on the computer ([how to log in](network.md#connect-to-the-robot)), not in the container, and put the service's name in
place of `<unit>`. What the last five do to the maker's services was not tried on the robot, except [a stop of `button_scan.service`](#three-services-that-do-more-than-their-name-says).

| Task | Command | Effect |
|---|---|---|
| See its state | `systemctl status <unit>` | Changes nothing |
| Read its messages | `journalctl -u <unit> -b` | Changes nothing; shows messages since the last start of the computer |
| Read its unit file | `systemctl cat <unit>` | Changes nothing |
| Stop it | `sudo systemctl stop <unit>` | Stops it now; an enabled unit starts again at the next power-on |
| Start it | `sudo systemctl start <unit>` | Starts it now |
| Restart it | `sudo systemctl restart <unit>` | Stops and starts it |
| Keep it from starting at power-on | `sudo systemctl disable <unit>` | Does not stop it now |
| Let it start at power-on again | `sudo systemctl enable <unit>` | Does not start it now |

The usual reason to disable one is to have the robot come up without moving; the steps for that are on [operations](operations.md#choose-what-starts-at-power-on).

For the maker's services `journalctl` shows only that they started or ended, because their unit files throw away what the programs print. The messages of the robot's programs are in the container, under
`/home/ubuntu/.ros/log`. The Wi-Fi program writes a file of its own, `/home/ubuntu/wifi_manager/wifi.log` on the computer.

How this is known: the commands are systemd's own. That the output is thrown away was measured on 2026-12-29 (the unit files on the robot).

### Three services that do more than their name says

Before you use the commands on one of these three, know what else happens:

Starting or restarting `start_app_node.service` moves the legs and the arm into the start pose, so put the robot on the floor or on a support first. It also restarts Docker, which ends every
shell you have open in the container (inferred). Follow the steps on [operations](operations.md#start-the-robots-programs-again).

Stopping `wifi.service` once the network is up should only freeze the blue network light (inferred). Before that, a stop costs you the hotspot or the connection. Starting it again takes the network down and
sets it up anew, so a login over Wi-Fi ends (inferred). See [changing the network](network.md#changing-the-network).

The program behind `button_scan.service` also holds the control board's serial port `/dev/rrc` open, because the board makes its beeps. Stop the service before a program of yours uses that port alone,
because the maker's stop script does not end it ([steps](operations.md#free-the-control-boards-port-as-well)). The two buttons then do nothing until you start it again. If you mean to open that port yourself, read this first:

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](../api/control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

The buttons depend on the control board as well. Without the board on USB the program behind `button_scan.service` ends at once, systemd starts it again every 5 seconds, and both buttons are dead (inferred).

How this is known: the scripts and unit files on the robot; the restart of the first service from [Hiwonder's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) page 90. That the port is free once `button_scan.service` is stopped was [measured on 2026-12-29](../evidence/2026-12-29-makers-system-after-restarts/README.md). The other effects were not tried.

### Put the network and button services back

If the unit files of `wifi`, `find_device`, `remote` and `button_scan` are lost or damaged, the maker's script `install.sh` in `/home/ubuntu/wifi_manager` puts them back (not tried on the robot). It copies the unit files of the folder in which you call it, so change to
its own folder first. It enables and starts the four services, and the network connection is set up anew. The steps are on [helper scripts](../rebuild/helper-scripts.md#installer-of-the-network-and-button-units).

How this is known: Hiwonder's code (the script on the robot).

## Stock services that matter

The maker's services stand on others that come with Ubuntu, with NVIDIA's software or with Docker. This page covers the 21 that a programmer may need to know. Leave these five running, because the robot's programs or your way in depend on them:

<!-- BEGIN GENERATED table file=data/software/systemd-units.yaml columns=unit,purpose,stops_working where=group:stock,safe_to_stop:no notes=no -->
| Unit | Purpose | What stops working without it |
|---|---|---|
| docker.service | Runs Docker, and with it the container that holds ROS 2 and all of the robot's programs. | Everything that needs ROS 2. |
| containerd.service | Works under Docker: it starts and watches the processes of containers. | New containers cannot be started. |
| NetworkManager.service | Manages the network connections; the maker's Wi-Fi program gives it its orders. | The hotspot and the connection to your network. |
| wpa_supplicant.service | Handles the protected Wi-Fi link under NetworkManager. | Wi-Fi. |
| ssh.service | Lets you log in on the command line over the network. | New logins over SSH. |
<!-- END GENERATED -->

The first row is the one to remember. Whatever stops or restarts `docker.service` ends the container and every program in it, and the robot's programs come back only when `start_app_node.service` is started again (inferred).

You can stop any of the other sixteen and keep the robot's motion and your network login (inferred). They fall into these groups:

- **You may use them yourself:** `gdm.service` (the desktop), `nxserver.service` (the remote desktop NoMachine), `bluetooth.service` and `jtop.service` (the monitoring program jtop). The gamepad does not need
  the computer's Bluetooth, because it reaches the robot through the control board.
- **They do one job at the start and are done:** `nv.service`, `nvpmodel.service`, `nvzramconfig.service`, `nv-l4t-usb-device-mode.service` and `snapd.service`. What happens if the first one, NVIDIA's set-up of the hardware, does not run is not known, so
  leave it enabled. The fourth gives you the login over a USB cable.
- **They look for hardware that this robot does not have:** `nvargus-daemon.service` (ribbon cable cameras) and `ModemManager.service` (mobile phone modems).
- **They act on a timer:** `apt-daily.timer` fetches package lists, and `apt-daily-upgrade.timer` starts Ubuntu's own installing of updates. It installs nothing on this robot, because the package `unattended-upgrades` is missing (inferred).
- **It sets the clock:** `systemd-timesyncd.service` does so once the network is up. Until then the clock is wrong, and then it [jumps](startup.md#the-clock-is-wrong-for-a-while-after-the-start).
- **They do not run:** `nvgetty.service` and `nv-l4t-bootloader-config.service`, which the next two sections explain.

What each one does and what you lose without it is in [the complete list](#all-stock-services). To list every service on your own robot, type `systemctl list-unit-files`. The robot's timers are in the
[reading of 2026-12-29](../evidence/2026-12-29-computer-and-container/service-timers.txt).

How this is known: measured on 2026-12-29 (systemd's lists on the robot). The path of the gamepad is from Hiwonder's code.

### Keep the login console off the lidar's port

`nvgetty.service` is the one stock service that must stay disabled. It would offer a login console on the serial port `ttyTHS1`, at 115200 baud, and that is the port to which [the lidar](../hardware/lidar.md) is connected.

NVIDIA's own system image has the service enabled. So disable it after a fresh installation, and again whenever the package `nvidia-l4t-init` was updated, because that package brings back the link that enables it:

```sh
sudo systemctl disable nvgetty.service
```

The command takes effect at the next start (not tried on the robot). Do not be misled by the service's description: it names another port, `ttyTHS0`, which this computer does not have.

How this is known: on the examined robot the service was disabled (measured). The port and NVIDIA's setting are from [NVIDIA's card image for the Nano](../overview/references.md#nvidia-jetpack-461-card-image) section "/etc/systemd/nvgetty.sh"
and [NVIDIA's packages of R32.7.6](../overview/references.md#nvidia-l4t-r3276-packages) section "nvidia-l4t-init".

### Failures that are normal

If you look for failed services after a start, you will find some that you can ignore. `nv-l4t-bootloader-config.service` failed on the examined robot, and nobody noticed anything missing because of it. It is meant for a computer module that keeps its start-up code in a separate flash chip,
and this module has built-in memory instead; that is the likely cause (inferred). Two readings fit it. The settings name `/dev/mtdblock0` as the chip's device file, and the maker's system has no such file. And [another system](../hardware/computer-under-another-system.md#switch-off-the-search-for-a-start-up-chip) that looked for the chip got no answer.

Six services left over from another robot of the maker cannot run here either (inferred). They are under [services left over and not used](#services-left-over-and-not-used).

How this is known: the failure was measured on 2026-12-29, but its messages were not read. The missing device file was measured on the same day, and the search by another system from 2026-12-29 to 2026-12-31 ([reading](../evidence/2026-12-29-computer-qspi-controller/README.md)).

## What survives a restart

What you enable or disable stays so after a restart of the computer. What you only stop or start does not. Two things can undo your choice. An update of `nvidia-l4t-init` enables `nvgetty.service` again, and `install.sh` enables
the four network and button services.

Of the maker's services only the Wi-Fi program keeps a log file of its own on the computer. The system journal is not kept over a restart: afterwards `sudo journalctl --list-boots` listed the running start and no other. So to read what happened before a restart, do not look in the journal but in two text files, which stay on the card. Ubuntu's own `rsyslog.service` writes the system's messages to `/var/log/syslog` and the kernel's to
`/var/log/kern.log`, and after a restart both still held messages from before it. Times in them are Hong Kong time. Copy messages that you need all the same, because Ubuntu deletes old ones after some days. The kernel itself can tell [why the computer last restarted](operating-system.md#why-the-computer-last-restarted), and after a restart by software also the last messages from before it.

How this is known: the first two sentences are how systemd works. That `rsyslog.service` is enabled and runs was measured on 2026-12-29; its settings were not read. The [journal and the two text files](../evidence/2026-12-29-makers-system-after-restarts/README.md) were read that day after restarts that a watchdog had forced. The log files were measured, and the two exceptions are read from the package and the script.

## Reference

Look here for a command, a unit file, a log or a state that the sections above do not name. The services that this robot does not use come last.

### All services of the maker

Open the first list to see what systemd runs, and when it runs it again; open the second for the files.

<details>
<summary>The maker's six services: command, order, restarts and log, with notes</summary>

<!-- BEGIN GENERATED table file=data/software/systemd-units.yaml columns=unit,command,starts_after,at_boot,restart_policy,log where=group:maker -->
| Unit | Command | Starts after | At start-up | Restarts | Log |
|---|---|---|---|---|---|
| start_app_node.service | /bin/bash /home/ubuntu/software/start_node.sh | NetworkManager.service, time-sync.target | keeps-running | no (a delay of 30 s is also set, but has no effect without restarts) | nowhere: the unit throws away what its program prints; the robot's programs write logs under /home/ubuntu/.ros/log in the container |
| wifi.service | /home/ubuntu/wifi_manager/wifi.py | NetworkManager.service | keeps-running | none set (systemd's default is no restart) | /home/ubuntu/wifi_manager/wifi.log on the computer (the program's own file); what it prints is thrown away |
| button_scan.service | /home/ubuntu/wifi_manager/button_scan.py | NetworkManager.service | keeps-running | always, after 5 s | nowhere: the unit throws away what its program prints |
| find_device.service | /home/ubuntu/wifi_manager/find_device.py | NetworkManager.service | keeps-running | always, after 5 s | nowhere: the unit throws away what its program prints |
| remote.service | /home/ubuntu/wifi_manager/remote.py | NetworkManager.service | keeps-running | always, after 5 s | nowhere: the unit throws away what its program prints |
| expand_rootfs.service | /home/ubuntu/software/.expand_rootfs.sh | NetworkManager.service, time-sync.target | first-boot-only (inferred) | none set (systemd's default is no restart) | nowhere: the unit throws away what its program prints |

- **start_app_node.service:** To bring the robot's programs back after the stop script, Hiwonder's manual uses sudo systemctl restart start_app_node.service (chapter 1, page 90). HAZARD: the legs and the arm then move to the start pose, as after switching the robot on; put it on the floor or on a support first. The restart also starts Docker again, so every terminal that is open in the container ends (inferred from the start script). The manual also gives sudo systemctl stop start_app_node.service as a second way to stop the programs. Another source says: Hiwonder's public code has a unit of the same name (src/bringup/scripts/start_app_node.service) that starts the launch file directly and restarts it always. It is made for a robot without a container, so do not use it on this one.
- **button_scan.service:** The program also opens the control board's serial port, to sound the buzzer, and keeps it open beside the robot's driver. A program of your own that needs the port alone must stop this service too. On 2026-12-29 no program held the port any more after the maker's stop script and a stop of this service, tried twice with the servos without power. Without the control board on USB the program ends at once and is started again every 5 s, and both buttons are dead (inferred from its code).
- **expand_rootfs.service:** Hiwonder's public code has a unit of the same name that points at a script in the ROS 2 workspace instead.
<!-- END GENERATED -->

</details>

<details>
<summary>The maker's six services: state as shipped, unit file, and the page about each</summary>

<!-- BEGIN GENERATED table file=data/software/systemd-units.yaml columns=unit,state_as_shipped,unit_file,page,origin,known_by where=group:maker notes=no -->
| Unit | State as shipped | Unit file | Page | Origin | Known by |
|---|---|---|---|---|---|
| start_app_node.service | enabled | /etc/systemd/system/start_app_node.service | [software/startup.md](startup.md) | custom (Hiwonder) | measured |
| wifi.service | enabled | /etc/systemd/system/wifi.service | [software/network.md](network.md) | custom (Hiwonder) | measured |
| button_scan.service | enabled | /etc/systemd/system/button_scan.service | [hardware/expansion-board.md](../hardware/expansion-board.md) | custom (Hiwonder) | measured |
| find_device.service | enabled | /etc/systemd/system/find_device.service | [software/network.md](network.md) | custom (Hiwonder) | measured |
| remote.service | enabled | /etc/systemd/system/remote.service | [software/network.md](network.md) | custom (Hiwonder) | measured |
| expand_rootfs.service | disabled | /etc/systemd/system/expand_rootfs.service | [software/storage-and-boot.md](storage-and-boot.md) | custom (Hiwonder) | measured |
<!-- END GENERATED -->

</details>

### All stock services

Open the first list to decide about one service; the second leads to the page that explains its subject.

<details>
<summary>The 21 stock services: purpose, start-up and what stops without each, with notes</summary>

<!-- BEGIN GENERATED table file=data/software/systemd-units.yaml columns=unit,purpose,at_boot,safe_to_stop,stops_working,origin,known_by where=group:stock -->
| Unit | Purpose | At start-up | Safe to stop | What stops working without it | Origin | Known by |
|---|---|---|---|---|---|---|
| docker.service | Runs Docker, and with it the container that holds ROS 2 and all of the robot's programs. | keeps-running | no (inferred) | Everything that needs ROS 2. | off the shelf | measured |
| containerd.service | Works under Docker: it starts and watches the processes of containers. | keeps-running | no (inferred) | New containers cannot be started. | off the shelf | measured |
| NetworkManager.service | Manages the network connections; the maker's Wi-Fi program gives it its orders. | keeps-running | no (inferred) | The hotspot and the connection to your network. | off the shelf | measured |
| wpa_supplicant.service | Handles the protected Wi-Fi link under NetworkManager. | keeps-running | no (inferred) | Wi-Fi. | off the shelf | measured |
| ssh.service | Lets you log in on the command line over the network. | keeps-running | no (inferred) | New logins over SSH. | off the shelf | measured |
| gdm.service | Starts the graphical desktop. | keeps-running | yes (inferred) | The desktop, and remote desktop with it. | off the shelf | measured |
| nxserver.service | NoMachine, a remote desktop program. | keeps-running | yes (inferred) | Remote desktop with NoMachine, which the maker's manual uses. | off the shelf | measured |
| bluetooth.service | Runs the computer's Bluetooth. | keeps-running | yes (inferred) | Bluetooth devices attached to the computer. | off the shelf | measured |
| jtop.service | Collects processor, graphics, temperature and power readings for the monitoring program jtop. | keeps-running | yes (inferred) | The program jtop on the computer. | off the shelf | measured |
| nvpmodel.service | Sets NVIDIA's power mode at every start, from /etc/nvpmodel.conf. | runs-once | yes (inferred) | The computer keeps the mode it starts with. | off the shelf | measured |
| nvzramconfig.service | Makes the four compressed swap areas in working memory at every start. | runs-once | yes (inferred) | If it does not run at the start, only the swap file is left. | off the shelf | measured |
| nv.service | NVIDIA's set-up of the hardware at every start; most of NVIDIA's other services wait for it. | runs-once | yes (inferred) | If it does not run at the start: not known. | off the shelf | measured |
| nvargus-daemon.service | NVIDIA's camera service, for cameras on the ribbon cable sockets. | keeps-running | yes (inferred) | Nothing on this robot. | off the shelf | measured |
| nvgetty.service | Would offer a login console on a serial port of the 40-pin header. | not-started | yes (inferred) | Nothing. | off the shelf | measured |
| nv-l4t-usb-device-mode.service | Makes the computer appear as a USB device, with a network and a serial console, to another computer that is connected to its USB device socket. | runs-once | yes (inferred) | A login over a USB cable. | off the shelf | measured |
| nv-l4t-bootloader-config.service | Would set up start-up code that is kept in a separate flash chip. | fails | yes (inferred) | Nothing that was noticed. | off the shelf | measured |
| ModemManager.service | Looks for mobile phone modems among the USB and serial devices. | keeps-running | yes (inferred) | Mobile phone modems. | off the shelf | measured |
| systemd-timesyncd.service | Sets the clock from the network. | keeps-running | yes (inferred) | The clock is no longer corrected. | off the shelf | measured |
| apt-daily.timer | Lets Ubuntu fetch the lists of new packages by itself: twice a day, and also 15 to 45 minutes after a start. | keeps-running | yes (inferred) | New package lists are not fetched by themselves. | off the shelf | measured |
| apt-daily-upgrade.timer | Starts Ubuntu's own installing of updates once a day; without the package unattended-upgrades it installs nothing. | keeps-running | yes (inferred) | Nothing on this robot, because the package that would install the updates is missing. | off the shelf | measured |
| snapd.service | Manages programs in Ubuntu's snap format; none is installed. | runs-once | yes (inferred) | Installing snaps. | off the shelf | measured |

- **docker.service:** The maker's start script restarts it at every power-on, so the container starts twice.
- **jtop.service:** Installed with the Python package jetson-stats, not by NVIDIA.
- **nvgetty.service:** Leave it disabled: the lidar is connected to a serial port of the computer, ttyTHS1. NVIDIA's script opens exactly that port on this processor, at 115200 baud, and NVIDIA's own image has the service enabled, so switch it off after a fresh installation, and again whenever the package nvidia-l4t-init was updated, because the package carries the link that enables it. The unit's description names another port, ttyTHS0, which this computer does not have.
- **nv-l4t-bootloader-config.service:** It failed on 2026-12-29. Its description is about a flash chip of type QSPI. The settings file /etc/nv_boot_control.conf names the set-up for a module with such a chip and a memory card (jetson-nano-qspi-sd), while this module has built-in memory. By NVIDIA's script the service then asks that chip for the version of its start-up code and ends with an error when it gets none; so this is the likely cause, though the messages of the failure were not read. It fits that the device file the settings name for the chip, /dev/mtdblock0, does not exist under the maker's system, and that another system got no answer when it looked for the chip.
- **ModemManager.service:** One of the maker's device rules is meant to keep it away from the control board's serial port.
- **systemd-timesyncd.service:** At each start the clock is wrong until the network is up. On 2026-12-29 it jumped forward by 2 hours and 27 minutes between 20 and 40 seconds after the kernel started, so times in log files before and after the jump do not fit together. The package ntp is also installed; its service is enabled and was not running.
- **apt-daily.timer:** The run after a start comes from a settings file of NVIDIA's package nvidia-l4t-configs (/etc/systemd/system/apt-daily.timer.d/override.conf); apt-daily-upgrade.timer has the same.
- **apt-daily-upgrade.timer:** The package unattended-upgrades is not among the computer's packages, so the timer installs nothing (inferred).
<!-- END GENERATED -->

</details>

<details>
<summary>The 21 stock services: state as shipped, and the page about each</summary>

<!-- BEGIN GENERATED table file=data/software/systemd-units.yaml columns=unit,state_as_shipped,page,known_by where=group:stock notes=no -->
| Unit | State as shipped | Page | Known by |
|---|---|---|---|
| docker.service | enabled | [software/container.md](container.md) | measured |
| containerd.service | enabled | [software/container.md](container.md) | measured |
| NetworkManager.service | enabled | [software/network.md](network.md) | measured |
| wpa_supplicant.service | enabled | [software/network.md](network.md) | measured |
| ssh.service | enabled | [software/network.md](network.md) | measured |
| gdm.service | static | [software/operating-system.md](operating-system.md) | measured |
| nxserver.service | enabled | [software/network.md](network.md) | measured |
| bluetooth.service | enabled | [software/operating-system.md](operating-system.md) | measured |
| jtop.service | enabled | [software/operating-system.md](operating-system.md) | measured |
| nvpmodel.service | enabled | [software/operating-system.md](operating-system.md) | measured |
| nvzramconfig.service | enabled | [software/storage-and-boot.md](storage-and-boot.md) | measured |
| nv.service | enabled | [software/operating-system.md](operating-system.md) | measured |
| nvargus-daemon.service | enabled | [software/operating-system.md](operating-system.md) | measured |
| nvgetty.service | disabled | [hardware/lidar.md](../hardware/lidar.md) | measured |
| nv-l4t-usb-device-mode.service | enabled | [software/network.md](network.md) | measured |
| nv-l4t-bootloader-config.service | enabled | [software/storage-and-boot.md](storage-and-boot.md) | measured |
| ModemManager.service | enabled | [software/operating-system.md](operating-system.md) | measured |
| systemd-timesyncd.service | enabled | [software/operating-system.md](operating-system.md) | measured |
| apt-daily.timer | enabled | [software/operating-system.md](operating-system.md) | measured |
| apt-daily-upgrade.timer | enabled | [software/operating-system.md](operating-system.md) | measured |
| snapd.service | enabled | [software/operating-system.md](operating-system.md) | measured |
<!-- END GENERATED -->

</details>

### Services left over and not used

Seven more unit files lie on the robot and do nothing useful. Six belong to the maker's JetAuto robot: `hw_button_scan`, `hw_find`, `hw_remote` and `hw_wifi` are older forms of today's services;
`clear_log` was to clear log files, by its name, and `jupyter` to start the notebook program JupyterLab. They are enabled, but their programs cannot start, because they need a folder of that other robot (inferred). The seventh, `pulseaudio.service`, is disabled;
the container's sound goes to the PulseAudio of a desktop session. An eighth, `create_ap.service`, is not in the table, because its unit file was not read. By its name it belongs to a public hotspot program; no program of the maker was found to use it, and a rebuild can leave it out.

<details>
<summary>The seven unused services: purpose, state and command</summary>

<!-- BEGIN GENERATED table file=data/software/systemd-units.yaml columns=unit,purpose,state_as_shipped,command,origin,known_by where=group:unused -->
| Unit | Purpose | State as shipped | Command | Origin | Known by |
|---|---|---|---|---|---|
| hw_button_scan.service | Older form of button_scan.service, from the maker's JetAuto robot. It does nothing on this robot: the program's folder belongs to another of the maker's robots. | enabled | /home/jetauto/hiwonder-toolbox/hw_button_scan.py | custom (Hiwonder) | measured |
| hw_find.service | Older form of find_device.service, from the maker's JetAuto robot. It does nothing on this robot: the program's folder belongs to another of the maker's robots. | enabled | /home/jetauto/hiwonder-toolbox/hw_find.py | custom (Hiwonder) | measured |
| hw_remote.service | Older form of remote.service, from the maker's JetAuto robot. It does nothing on this robot: the program's folder belongs to another of the maker's robots. | enabled | /home/jetauto/hiwonder-toolbox/hw_remote.py | custom (Hiwonder) | measured |
| hw_wifi.service | Older form of wifi.service, from the maker's JetAuto robot. It does nothing on this robot: the program's folder belongs to another of the maker's robots. | enabled | /home/jetauto/hiwonder-toolbox/hw_wifi.py | custom (Hiwonder) | measured |
| clear_log.service | By its name it clears log files, on the maker's JetAuto robot. It does nothing on this robot: the program's folder belongs to another of the maker's robots. | enabled | /home/jetauto/jetauto_ws/src/jetauto_bringup/scripts/clear_log.py | custom (Hiwonder) | measured |
| jupyter.service | Would start the notebook program JupyterLab in the home folder of the maker's JetAuto robot. It does nothing on this robot: the program's folder belongs to another of the maker's robots. | enabled | /usr/local/bin/jupyter-lab | custom (Hiwonder) | measured |
| pulseaudio.service | Would run the sound program PulseAudio for the whole system. The robot does not use it: the container's settings send its sound to the PulseAudio of a desktop session. | disabled | /usr/bin/pulseaudio, for the whole system | unknown | measured |

- **pulseaudio.service:** Who added the file is not recorded; it is dated 2022-08-16.
<!-- END GENERATED -->

</details>

How this is known: the unit files and their states are measured. That the six cannot start is inferred from the folder that their unit files name.

**Next:** [the container](container.md), which `docker.service` keeps running and in which the robot's programs live, or [operations](operations.md) to stop and start those programs safely.

## Open questions

What is missing most is the trial. Until somebody has stopped each service on a robot that rests on a stand, treat "safe to stop" as a reasoned guess.

<!-- BEGIN GENERATED unknowns files=data/software/systemd-units.yaml -->
_No value in the records entered so far is marked unknown._
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Failures that are normal:** read why the service failed (`systemctl status nv-l4t-bootloader-config.service` and `journalctl -b -u nv-l4t-bootloader-config.service`, as administrator) and enter its message.
- TODO(robot-on): **What survives a restart:** say how large the system journal may grow (`journalctl --disk-usage`).
- TODO(robot-on): stop each of the maker's services, one at a time (of `button_scan.service` only the release of the port was tried), with the robot's body on a stand, its feet clear of the floor and the arm supported, and record what stops working and whether a joint goes limp.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>6 places cited</summary>

  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function packet_report_gamepad

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic)): sheet 1, serial download circuit and buttons
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - page 90
  - section 1.7.1
  - section 1.4.2.3
- [Hiwonder's manual, chapter 6](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/6_ROS+OpenCV_Course.html) ([details](../overview/references.md#maker-manual-chapter-6)): page 3
- [NVIDIA's card image for the Nano](https://developer.nvidia.com/jetson-nano-sd-card-image) ([details](../overview/references.md#nvidia-jetpack-461-card-image)): section "/etc/systemd/nvgetty.sh"
- [NVIDIA's packages of R32.7.6](https://repo.download.nvidia.com/jetson/t210) ([details](../overview/references.md#nvidia-l4t-r3276-packages))
  - section "nvidia-l4t-init"
  - section "nvidia-l4t-configs"

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
