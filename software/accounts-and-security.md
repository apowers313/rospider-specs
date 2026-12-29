<!--
title: Accounts and security
description: "How to protect the robot -- what to do first, how to change the passwords, which programs send data to outside companies, and when support for its software ends."
part: software
status: draft
order: 13
group: Run it and set it up
-->
# Accounts and security

Two passwords protect the robot. The hotspot's password lets a device into the Wi-Fi network that the robot opens. The
login account's password lets a person into the robot's computer, on the command line and on the remote desktop. Both are
printed in the maker's public manual, so change them first, and check each new one at once, because a mistake can lock you out.
Then decide which network the robot is in, which of its programs run, and whether any of them may send speech or pictures to
an outside company. Take care over these choices, because the system of the robot's computer no longer gets free fixes from its publisher.

The steps come from the maker's manual, from its Wi-Fi program and from the ordinary use of Ubuntu. None of them was tried for
this page. What this spec publishes about security, and when, is set by [SECURITY](../SECURITY.md).

Read first: [connect to the robot](network.md#connect-to-the-robot), which tells how to log in. The steps below begin there.

## How a login reaches the robot

The drawing follows one login from your computer to the robot's programs, and on to the point where some of them send data
to an outside company. The numbers in brackets show where each of the [four steps](#do-these-first) takes hold.

```mermaid
flowchart TB
  you(["Your computer"]) -- "hotspot's password (2)" --> net["The robot's network (3)"]
  net -- "account's password (1)" --> host
  host["The robot's computer:<br/>Ubuntu 18.04 and<br/>its services (4)"] -- "a shell that you open there" --> box["Container inside it:<br/>Ubuntu 22.04, ROS 2<br/>and the robot's programs"]
  box -- "only if you start one" --> voice["Online voice and<br/>AI programs"]
  voice -- "speech, camera pictures" --> out(["Outside companies"])
```

Your computer first has to be in the same network as the robot. As shipped, that is the robot's own hotspot, and joining it
takes the hotspot's password. If you set the robot to join your network instead, your network's password takes that place. The
hotspot's password stays important even then, because the robot opens the hotspot again whenever it cannot join your network.

Next you log in to the robot's computer, a Jetson Nano, over SSH, the usual command line login. The account is the one that the
maker's manual names. NoMachine, the remote desktop program, uses the same account. You are now in Ubuntu 18.04. Here run the
services, background programs that Ubuntu starts by itself.

The robot's own programs are one layer further in. They run in [the container](container.md), a closed-off second system
with Ubuntu 22.04 and ROS 2, the messaging system that joins the programs. To work there you open
[a shell in the container](container.md#getting-a-shell-with-ros-ready) from your login. Some of the maker's voice and AI programs there use
online services, so they send data out of the robot while they run. Which other servers the robot contacts by itself
[is only partly known](network.md#connections-the-robot-makes-by-itself).

This has three consequences:

- One new password for the account covers both the command line and the remote desktop, but the hotspot needs its own change.
- The network that you choose for the robot also decides which other devices share it with the robot.
- The robot holds two systems, and their support ends on [different dates](#end-of-support).

How a program of your own connects over the network is on [network services](../api/network-services.md).

How this is known: Hiwonder's document for the hotspot, the account and NoMachine
([Hiwonder's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.3.2.2, section 1.4.2.1 and section 1.4.2.4); Hiwonder's code
for the return to the hotspot (not tried) and for the online services; the two systems are measured.

## Do these first

Four steps protect the way that you have just followed. Take them in this order, on the day you get the robot. The first two replace the passwords that
anyone can read in the manual. The third limits which devices share a network with the robot. The fourth limits how long the
robot is on and which services run on it.

### 1. Change the password of the login account

You need the present password for this; the manual prints it in the section that also names the account.
[Log in to the computer](network.md#connect-to-the-robot), then type (not tried on the robot):

```sh
passwd
```

It asks for the present password once and for the new one twice. To check the new one, leave this login open, and log in a
second time from another terminal. If that fails, the first login is still there, so you can run `passwd` again. You go back the
same way.

NoMachine uses the same account, so give the new password there too.

### 2. Change the hotspot's password

The account has its new password now, but the hotspot still has the one from the manual. The manual names the file with the network
settings but gives no steps for this change, so the steps here follow from the maker's Wi-Fi program, which reads that file (not
tried on the robot).

Do this while the robot is in its own hotspot, as shipped, because only then can you see at once whether the new password works. Stop any walk first:
the change cuts your connection, and [a lost connection does not end a walk](../api/network-services.md#how-a-reading-reaches-your-device).

1. On the robot's computer, open `/home/ubuntu/wifi_manager/wifi_conf.py` in an editor. Look for the line that sets the hotspot's
   password, note what it says now, and put a password of your own of at least 8 letters and digits in its place.

2. Restart the Wi-Fi program. This ends a login over Wi-Fi, because the program sets the network up anew.

   ```sh
   sudo systemctl restart wifi.service
   ```

3. Wait for the hotspot. The blue network light flashes slowly, half a second on and half a second off, when
   [the hotspot is chosen](network.md#what-the-network-light-shows). Join it again with the new password, then log in.

If the new password has no effect, a network chosen in the phone app may be in use. While it is, the file has no effect
([changing the network](network.md#changing-the-network)). If you cannot get back in over Wi-Fi, use the login over a USB cable that the manual
describes ([connect without Wi-Fi](network.md#connect-without-wi-fi); not tried on the robot). To go back, undo the change
in the file and restart the service.

Every device that joined with the old password has to join again. Whether the phone app needs more than that is not known yet.

### 3. Keep the robot on a network of its own

With both passwords changed, choose where the robot stays. If you want it in a network with a router, do not take the one that all
your devices use. Take a guest network, or a separate router that only the robot and the devices you use with it join, because then only
those share a network with it. The phone app and your own programs must be in the same network as the robot, so the devices they run on belong there too.

[Changing the network](network.md#changing-the-network) has the steps, how to see that the robot has joined, and the way back.

### 4. Switch off what you do not use

The last step is about time and services. Switch the robot off when nobody works with it. Support the body and the arm first,
because every joint goes limp when the power is cut. The order of steps is on [operations](operations.md#shut-down-and-switch-off).

A background service that you do not need can stay off while the robot is on. If you never use the remote desktop, for example,
`nxserver.service`, the service of NoMachine, can be stopped safely (inferred). But without `ssh.service` nobody can log in on the command line any
more. So read the row of a service on [systemd services](systemd-services.md) before you act. It says whether the service can be
stopped safely and what stops working without it. The commands to switch one off and on again are there too.

How this is known: Hiwonder's document where the manual is named, in
[Hiwonder's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) (section 1.3.2.2 for the hotspot's password, section 1.4.2.1 for the
account, section 1.4.2.2 for the settings file, section 1.4.2.3 for the USB cable, section 1.4.2.4 for NoMachine). The second step is from
Hiwonder's code (`/home/ubuntu/wifi_manager/wifi.py` on the robot). What stopping a service does is inferred from its program. The
rest is the ordinary use of Ubuntu.

## Data sent to outside companies

The four steps are about who gets in; this section is about what goes out. Most of the maker's voice and AI programs send what you say
to an online service, and those that look also send camera pictures. They do this by design, because the language and picture models
that answer you run at those companies. The programs need accounts of your own there.

None of the programs known to use an online service starts by itself, so nothing goes to these companies until you start one. To stop the
sending, end the program with Ctrl+C in its terminal.

The setting `ASR_LANGUAGE`, the language that the programs listen and speak in, decides which company gets the data:

- **`English`, the value as shipped:** speech and text go to OpenAI, pictures to OpenRouter.
- **`Chinese`:** speech and text go to Alibaba Cloud, the pictures of most programs to StepFun.

Two entries of the [complete table](#reference) differ. The function calling example sends its text to OpenRouter, not to OpenAI, when the
language is English. In the stand-alone demonstrations the file that you start decides. What is sent for each job, such as the sound
after the wake word, is on [speech and answers](../rebuild/large-model-programs.md#what-goes-to-which-service).

One voice program does start by itself, if the maker's voice device is plugged in: `voice_control_move`, which recognizes a few fixed
orders on the robot. Whether the speech library of the company iFLYTEK, which it uses, also contacts that company is not known. This program makes the
robot walk, so read [spoken orders](../api/using-display-and-controls.md#spoken-orders) before you plug the device in.

What each program does and how to start it is under [voice and AI programs](../api/maker-applications.md#voice-and-ai-programs). What else it needs is
under [details of every program](../api/maker-applications.md#details-of-every-program).

How this is known: Hiwonder's code, not tried; that `ASR_LANGUAGE` is set to `English` is measured.

## End of support

Neither a password nor a careful choice of programs repairs a fault in the software itself. That takes an update from its
publisher, and after the dates below there are no more free ones. The table answers how long each part of the robot's two systems
still gets them; "Where" says which of the two it belongs to.

| Software | Where | Support ends | Stated by |
|---|---|---|---|
| Ubuntu 18.04 | the computer | May 2023; with Canonical's subscription Ubuntu Pro, May 2028 | [Ubuntu release cycle](../overview/references.md#canonical-ubuntu-release-cycle) |
| Jetson Linux R32 (NVIDIA's system software) | the computer | No date given. R32.7.6, the version on the examined robot, is the last release of this line. | [Jetson Linux R32.7.6 page](../overview/references.md#nvidia-jetson-linux-release-page) |
| Ubuntu 22.04 | the container | May 2027; expanded security maintenance, May 2032 | [Ubuntu release cycle](../overview/references.md#canonical-ubuntu-release-cycle) |
| ROS 2 Humble | the container | May 2027 | [REP 2000, ROS 2 releases](../overview/references.md#ros-rep-2000-standard) |

The first row matters most: the system that you log in to is past its free support, while the container's has it until May 2027.
So do not leave out the four steps above.

Do not answer the dates with an upgrade of the whole computer or container without a backup, because many versions in the container
fit each other only as they are. What to do instead is under [update the software](operations.md#update-the-software). The installed
versions are on [operating system](operating-system.md) and [software stack](software-stack.md).

The computer itself has a date too. NVIDIA's [Jetson product lifecycle](../overview/references.md#nvidia-jetson-product-lifecycle) page
says that the Jetson Nano module is available through January 2027. That is about buying the hardware, not about fixes.

How this is known: the publishers' pages, read on 2026-12-29. The version on the examined robot is measured.

## If you find a weakness

You may come upon a fault that no step on this page covers. The author of this spec cannot repair the robot, so report the
weakness to the maker, and not in a public issue or pull request. You may also report it here privately;
[SECURITY](../SECURITY.md) tells how.

## Reference

The folded table answers one question: which company does a given program send data to? Find the program by its name; the setting
`ASR_LANGUAGE` picks the company within the row. "Does not apply" means that the program itself uses no outside service.

<details>
<summary>The online service of each voice and AI program (12 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/applications.yaml columns=name,online_service,known_by where=kind:voice-or-ai notes=no -->
| Name | Online service | Known by |
|---|---|---|
| llm_control_move | with ASR_LANGUAGE set to English: OpenAI; set to Chinese: Alibaba Cloud | Hiwonder's code |
| llm_visual_patrol | with ASR_LANGUAGE set to English: OpenAI; set to Chinese: Alibaba Cloud | Hiwonder's code |
| llm_color_track | with ASR_LANGUAGE set to English: OpenAI; set to Chinese: Alibaba Cloud | Hiwonder's code |
| vllm_with_camera | with ASR_LANGUAGE set to English: OpenAI, and OpenRouter for pictures; set to Chinese: Alibaba Cloud, and StepFun for pictures | Hiwonder's code |
| vllm_track | with ASR_LANGUAGE set to English: OpenAI, and OpenRouter for pictures; set to Chinese: Alibaba Cloud, and StepFun for pictures | Hiwonder's code |
| vllm_navigation | with ASR_LANGUAGE set to English: OpenAI, and OpenRouter for pictures; set to Chinese: Alibaba Cloud, and StepFun for pictures | Hiwonder's code |
| vllm_navigation_transport | with ASR_LANGUAGE set to English: OpenAI, and OpenRouter for pictures; set to Chinese: Alibaba Cloud, and StepFun for pictures | Hiwonder's code |
| automatic_pick (package large_models_examples) | does not apply | Hiwonder's code |
| vllm_transport_dietitianl | with ASR_LANGUAGE set to English: OpenAI; set to Chinese: Alibaba Cloud | Hiwonder's code |
| Function calling (llm_control_progress) | with ASR_LANGUAGE set to English: OpenAI for speech, OpenRouter for text and pictures; set to Chinese: Alibaba Cloud | Hiwonder's code |
| voice_control_move (offline voice control) | unknown (read it from the robot while it is switched on) | Hiwonder's code |
| Stand-alone model demonstrations | OpenAI, OpenRouter or Alibaba Cloud, by the file | Hiwonder's code |
<!-- END GENERATED -->

</details>

Two more tables belong here and have no entries yet. The first is for the accounts, with how to change each one:

<!-- BEGIN GENERATED table file=data/software/accounts.yaml columns=account,where,purpose,how_to_change,origin,known_by sort=where -->
_Not entered yet._
<!-- END GENERATED -->

The second is for security points, each with what you can do about it:

<!-- BEGIN GENERATED table file=data/software/weaknesses.yaml columns=title,component,effect,owner_action,stops_working,origin,known_by -->
_Not entered yet._
<!-- END GENERATED -->

**Next:** this page ends the chapter on the software. Go on with [the API part](../api/README.md) to write programs of your own, or with
[operations](operations.md) for the daily commands, from stopping the programs to switching off.

## Open questions

Nobody has tried the four steps on a robot yet, so check after each one that you can still log in and that the phone app still
finds the robot. Which companies the voice programs contact was read in their code and not watched on the network.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Do these first:** test the change of the hotspot's password, and enter how the phone app joins again afterward.
- TODO(robot-on): **Do these first:** test the four steps in this order, and check afterward that walking, camera, lidar and phone app still work.
- TODO(robot-on): **Do these first:** steps to restrict network access are not entered yet.
- TODO(robot-on): **Data sent to outside companies:** record which outside servers the voice programs contact, and when, with the microphone array attached.
- TODO(ask-maker): whether the default logins are the same in the other kits and in the editions with another computer.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/large_models_examples/large_models_examples/vllm_with_camera.py
  - src/large_models_examples/large_models_examples/transport_dietitianl/vllm_transport_dietitianl.py
  - src/large_models_examples/large_models_examples/function_calling/llm_control.py the import lines
  - src/xf_mic_asr_offline/scripts/voice_control_move.py
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - section 1.3.2.2, section 1.4.2.1 and section 1.4.2.4
  - section 1.3.2.2
- [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-9)): page 11
- [Hiwonder's manual, chapter 11](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/11_Large_AI_Model_Course.html) ([details](../overview/references.md#maker-manual-chapter-11))

  <details>
  <summary>11 places cited</summary>

  - section 11.2.1
  - page 52
  - page 59
  - page 66
  - page 80
  - page 87
  - page 96
  - page 107
  - page 106
  - page 18
  - page 22

  </details>

- [Jetson product lifecycle](https://developer.nvidia.com/embedded/lifecycle) ([details](../overview/references.md#nvidia-jetson-product-lifecycle))
- [Ubuntu release cycle](https://ubuntu.com/about/release-cycle) ([details](../overview/references.md#canonical-ubuntu-release-cycle))
- [Jetson Linux R32.7.6 page](https://developer.nvidia.com/embedded/linux-tegra-r3276) ([details](../overview/references.md#nvidia-jetson-linux-release-page))
- [REP 2000, ROS 2 releases](https://github.com/ros-infrastructure/rep/blob/master/rep-2000.rst) ([details](../overview/references.md#ros-rep-2000-standard))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
