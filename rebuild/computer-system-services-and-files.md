<!--
title: Computer system services and files
description: "Services, device names and home folder of the computer -- what to switch off, which device rules to write, what lies in /home/ubuntu, and who makes the network."
part: rebuild
status: draft
order: 31
group: The computer and its software base
-->
# Computer system services and files

The services, device rules and home folder turn an Ubuntu system for the Jetson Nano into one that fits this robot. They free the lidar's port, give the lidar and the control board the names that the robot's programs look for, and hold the maker's scripts. They go onto the finished
[computer system image](computer-system-image.md), and the [start-up chain](start-up-chain.md) and the [container](../software/container.md) build on them. Remember one thing: one stock service, `nvgetty.service`, takes the lidar's port, and every update of NVIDIA's base package can switch it on again.

What this page rests on: readings of the examined robot on 2026-12-29, compared with NVIDIA's public image. No step of it was tried on a second computer.

Read first: [computer system image](computer-system-image.md), whose steps come before these.

## How these pieces work together

Follow the lidar from its plug to the program that reads it. Its wires end at a serial port of the 40-pin header, which the kernel calls `/dev/ttyTHS1`. NVIDIA's stock system opens a login prompt on this port, so that service must be off before anything else can read it. Then udev, Ubuntu's device manager, reads a rule file and adds the fixed name `/dev/lidar`. The container shares the computer's folder `/dev`, so the lidar's program finds the same name inside it.

The other device rules work in the same way for the control board and the camera. The home folder comes last: it holds the script that starts the robot's programs, and two folders that the container shares.

## Services to switch off and on

systemd, Ubuntu's service manager, starts many services beside Docker. NVIDIA's image is right in all but one that matters: `nvgetty.service` must be disabled. On this processor NVIDIA's script takes exactly the lidar's port, at 115200 baud. So switch it off with `sudo systemctl disable --now nvgetty.service`.

Do it after the update of the packages, and again after every later update or new installation of `nvidia-l4t-init`. That package carries the link that enables the service, so installing it puts the link back.

A few others differ from the image or look wrong at first sight:

- `nv-l4t-bootloader-config.service` fails at every start on the robot, and will on a correct copy. It looks for the separate start-up chip of the developer kit's module (`/dev/mtdblock0`), as the image's file `/etc/nv_boot_control.conf` tells it to, and this module has none (inferred from NVIDIA's script). At each start the same service first writes the module's own number into that file. Leave the file as it is; [the update](computer-system-image.md#why-the-empty-file-is-needed) says why.
- `hostapd.service` is masked and `isc-dhcp-server.service` is disabled. The robot needs neither, because NetworkManager makes the hotspot. The first comes with a package that the short commands leave out. The second is part of the image, and NVIDIA's USB cable link starts that package's program `dhcpd` by itself, so leave the package in and the service off.
- `jtop.service` is made and enabled by the Python package jetson-stats.
- The maker's own units are on [the start-up chain](start-up-chain.md). Seven more are left over from other robots, do nothing and are not needed: `hw_wifi`, `hw_find`, `hw_remote`, `hw_button_scan`, `clear_log`, `jupyter` and `pulseaudio`. An eighth, `create_ap.service`, carries the name of a public hotspot program, and no program of the maker was found to use it.

All others that a programmer may meet are on [systemd services](../software/systemd-services.md). The start-up places of the system outside systemd need no work. `/etc/rc.local` does not exist, `ubuntu` has no crontab, `/etc/cron.d` holds only Ubuntu's `anacron`, and `/etc/modules` is empty. `/etc/profile.d` has one file more than the image, `jtop_env.sh` of jetson-stats.

Ubuntu's two timers for updates, `apt-daily.timer` and `apt-daily-upgrade.timer`, are on and may stay so. They fetch package lists but install nothing, because the package `unattended-upgrades`, which would do that, is not installed (inferred). NVIDIA's package `nvidia-l4t-configs` lets both run 15 to 45 minutes after a start as well, so do not wonder at a busy network then.

How this is known: measured on 2026-12-29; the image's states read in the image. The part of `unattended-upgrades` is read in Ubuntu's own daily script, the use of `dhcpd` and the extra run of the timers in [NVIDIA's packages of R32.7.6](../overview/references.md#nvidia-l4t-r3276-packages).

## Device rules

With its port free, the lidar still needs the name under which the robot's programs look for it, and so does the control board. Such names come from the rules in `/etc/udev/rules.d`.

The robot has 16 rule files. Nine are NVIDIA's and come with the image, six are the maker's or a camera maker's, and one is for a motor controller that the robot lacks. Write the three marked "yes", and the next two if you have the device. Their content is on [helper scripts](helper-scripts.md#device-rules).

| File | From | Needed |
|---|---|---|
| `99-ttyACM0.rules`, `lidar.rules` | maker | yes: control board and lidar |
| `99-deptrum-libusb.rules` | the camera's driver | yes: depth camera |
| `xf_mic.rules`, `99-usb-cam.rules` | maker | only with a voice module or a USB camera |
| `99-obsensor-libusb.rules`, `91-odrive.rules` | others | no |
| `90-alsa-asound-tegra`, `91-xorg-conf-tegra`, `92-hdmi-audio-tegra`, `99-nv-l4t-usb-device-mode`, `99-nv-l4t-usb-host-config`, `99-nv-ufs-mount`, `99-nv-wifibt`, `99-tegra-devices`, `99-tegra-mmc-ra` (all `.rules`) | the image | come by themselves |

All files belong to root and have mode 644. After you write one, load it with `sudo udevadm control --reload` and `sudo udevadm trigger`, or start the computer again. [What was tried of this](../software/configuration.md#stable-device-names) is on configuration.

No driver has to be built or added. The Wi-Fi and Bluetooth drivers `rtl8822ce` and `rtk_btusb`, the control board's `cdc_acm` and the serial driver `ch341` are all in NVIDIA's kernel package.

How this is known: the folder listed on the robot on 2026-12-29 and compared with the image; the drivers found in NVIDIA's package `nvidia-l4t-kernel`.

## The home folder

The last thing on the card is the maker's part of `/home/ubuntu`, and it is small. The table says what lies where and which page describes it. Make `docker/tmp` and `software` before you make the container, because the container shares them. `software`, `docker`, `Desktop` and `.config` belong to `ubuntu:ubuntu`. The folders `software` and `docker` have mode 775, `Desktop` has 755, and `.config` and `.config/autostart` have 700. For the network and button programs of your own, place, owner and mode are your choice, by the rule in [the checklist](#every-file-that-you-place).

| Path | Holds | Described on |
|---|---|---|
| `software/` | `start_node.sh`, `slam.sh`, `navigation.sh`, `.expand_rootfs.sh`, their two icons and a copy of a shell set-up file. The container sees this folder under the same path | [start-up chain](start-up-chain.md), [helper scripts](helper-scripts.md) |
| `software/actionset_editor/`, `servo_tool/`, `tool/`, `lab_tool/`, `collect_picture/` | the five window programs, each with `main.py`, its window files and a starter script | [desktop tools](desktop-tools.md) |
| `software/actionset_editor/ActionGroups/` | stored motions, `*.d6a` | [stored motion files](stored-motion-files.md) |
| `/home/ubuntu/software/lab_tool/lab_config.yaml` | color limits | [camera calibrations](camera-calibrations.md#color-limits) |
| `software/roLabelImg/` | a program of others for marking pictures | [third-party software](third-party-software.md) |
| `wifi_manager/` | network and button programs, their units and `install.sh` | [start-up chain](start-up-chain.md#the-network-and-button-units) |
| `docker/tmp/` | empty exchange folder; in the container it is `/home/ubuntu/share/tmp` | [container](../software/container.md) |
| `.display.sh`, `.config/autostart/bash.desktop` | screen size | [start-up chain](start-up-chain.md#the-screen-script) |
| `Desktop/` | the maker's four icons beside NVIDIA's | [helper scripts](helper-scripts.md#desktop-icons) |

As far as it was seen, everything else in the folder belongs to Ubuntu or to programs that have no part in the robot. An empty `~/.zshrc` serves on the computer itself ([which scripts read it](helper-scripts.md#set-up-files-outside-the-chain)). The maker's shell set-up also reads a prompt theme from `~/.zsh/plugins/powerlevel10k`; that is looks only.

How this is known: listed on the robot on 2026-12-29. The list, in alphabetical order without regard to a leading dot, broke off after `.nx`. So any file or folder with a later name may be missing here, except `software` and `wifi_manager`, which were read by themselves. The content of `~/.zshrc` of the computer was not read.

## Network

The network needs one decision from you: what makes the wireless connection. On the robot the maker's program makes it at each start. If your copy leaves that program out, make a permanent connection with NetworkManager's command `nmcli`.

All else is done by NetworkManager 1.10.6 of the image, with its stock settings as far as they were seen. `wlan0` and `eth0` belong to it; the bridge and the two network ports of NVIDIA's USB cable link (`l4tbr0`, `rndis0`, `usb0`) do not. The wired profile is the automatic `Wired connection 1`. NetworkManager looks after `eth0` because NVIDIA's package `nvidia-l4t-configs` puts an empty file `10-globally-managed-devices.conf` into `/etc/NetworkManager/conf.d`, where Ubuntu's own rule would leave the cable out (inferred). The image brings it, so you have nothing to do. What a user sees is on [network](../software/network.md).

The clock is set over the network by `systemd-timesyncd`. The package `ntp` is installed and enabled beside it but was not running, so leave it out.

How this is known: measured on 2026-12-29. NetworkManager's settings files were not read on the robot; the empty file is in [NVIDIA's packages of R32.7.6](../overview/references.md#nvidia-l4t-r3276-packages).

## Check your copy

The tests for the services and device names stand with all others of the computer in the third group on [computer system image](computer-system-image.md#check-your-copy). One more shows that a rule file has no fault:

| Command | Expected |
|---|---|
| `udevadm test /sys/class/tty/ttyTHS1 2>&1 \| grep -E 'invalid\|lidar'` | a line with the link `lidar`, and no line with `invalid` that names one of your files |

A script without the right to be run, or a folder that belongs to root, fails without a message, because the maker's units throw their output away. So check owner and mode as well. The two commands only read; type them in `/home/ubuntu`:

| Command | Expected |
|---|---|
| `stat -c '%a %U %n' software docker/tmp Desktop .config/autostart` | `775 ubuntu software`, `775 ubuntu docker/tmp`, `755 ubuntu Desktop`, `700 ubuntu .config/autostart` |
| `stat -c '%a %U %n' software/*.sh software/*/*.sh Desktop/{SLAM,Navigation,Tool,arm}.desktop .display.sh` | `775 ubuntu` in every line: three scripts, five starters, four icons and the screen script |
| `ls -l /run/user/1000/pulse/native`, while the desktop session is open | a socket of `ubuntu` (its first letter is `s`); without it the container has no sound |

How this is known: owners and modes measured on 2026-12-29. The first command was worked out from the rule file and the others from the readings; none was run on the robot in this form.

## What a rebuild should not copy, and what it must

Leave out the eight left-over units, the package `ntp` and the two rule files marked "no". Copy exactly the names `/dev/lidar` and `/dev/rrc`, the disabled `nvgetty.service`, and the paths under `/home/ubuntu` that the table gives.

## Reference

### Every file that you place

This table is a checklist: it names every file of the maker's or of your own that a copy of the computer gets, with owner and mode, and the page that gives its content. Files that only an update or a package writes are not in it.

| File | Owner, mode | Needed | Content on |
|---|---|---|---|
| `/etc/udev/rules.d/99-ttyACM0.rules`, `lidar.rules`, `99-deptrum-libusb.rules` | root, 644 | yes | [device rules](helper-scripts.md#device-rules) |
| `/etc/udev/rules.d/xf_mic.rules`, `99-usb-cam.rules` | root, 644 | with a voice module or USB camera | [device rules](helper-scripts.md#device-rules) |
| `/etc/systemd/system/start_app_node.service` | root, 644 | yes | [start-up chain](start-up-chain.md#the-unit-that-starts-the-robots-programs) |
| `/etc/systemd/system/wifi.service`, `button_scan.service` | root, 644 | for hotspot and buttons | [network and button units](start-up-chain.md#the-network-and-button-units); your own form |
| `/etc/hostname`, `/etc/hosts`, `/etc/default/locale`, `/etc/fstab` | root, 644 | yes, changed after the update | [account and names](computer-system-image.md#account-names-and-places), [swap](computer-system-image.md#swap-and-power) |
| `/swapfile` | root, 600 | yes | [swap](computer-system-image.md#swap-and-power) |
| `~/software/start_node.sh` | ubuntu, 775 | yes | [start script](start-up-chain.md#the-start-script) |
| `~/software/slam.sh`, `navigation.sh` | ubuntu, 775 | for the two icons | [SLAM](helper-scripts.md#the-slam-starter), [Navigation](helper-scripts.md#the-navigation-starter) |
| `~/software/<tool>/<tool>.sh` for the five window programs | ubuntu, 775 | for the windows | [starters](helper-scripts.md#the-starters-of-the-windows) |
| `~/software/<tool>/`: `main.py`, window files, pictures, settings | ubuntu, 664 | for the windows | [desktop tools](desktop-tools.md) |
| `~/software/actionset_editor/ActionGroups/*.d6a` | ubuntu, 664 | for the motion editor | [stored motion files](stored-motion-files.md) |
| `~/Desktop/SLAM.desktop`, `Navigation.desktop`, `Tool.desktop`, `arm.desktop` | ubuntu, 775 | for comfort | [icons](helper-scripts.md#desktop-icons) |
| `~/.display.sh` | ubuntu, 775 | without a screen | [screen script](start-up-chain.md#the-screen-script) |
| `~/.config/autostart/bash.desktop` | ubuntu, 664 | with the file above | [screen script](start-up-chain.md#the-screen-script) |
| your own network and button programs | your choice, as is their place; a program that a unit runs with administrator rights belongs to root, and nobody else may write it | with their units | [how far they can be written again](start-up-chain.md#how-far-they-can-be-written-again) |
| `~/.zshrc` | ubuntu, 644 | yes, may be empty | [the home folder](#the-home-folder) |

Three stored motions of the original have the mode 644 or 600, and `main.py` of the motion editor has 775; neither has a use. `~` is `/home/ubuntu`.

How this is known: owners and modes measured on 2026-12-29, except those of `~/.zshrc`, `/swapfile` and the four files in `/etc`, which are Ubuntu's usual ones.

**Next:** [check the whole computer](computer-system-image.md#check-your-copy), then go on to the [start-up chain](start-up-chain.md), which starts the robot's programs.

## Open questions

The unread rest of the home folder is the only gap that could change how a copy behaves, because `.asoundrc` can choose the sound card for programs of the computer. The robot's own programs do not read it, because they run in the container (inferred).

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The home folder:** read `.asoundrc` (63 bytes), and look whether `.config/systemd` holds a service of the account itself. `.asoundrc` and `.config/systemd` are of August 2022.
- TODO(robot-on): **Network:** print `/etc/NetworkManager/NetworkManager.conf` and the folder `conf.d` beside it, and compare them with the image.

</details>

## References

<!-- BEGIN GENERATED references -->
- [NVIDIA's packages of R32.7.6](https://repo.download.nvidia.com/jetson/t210) ([details](../overview/references.md#nvidia-l4t-r3276-packages))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
