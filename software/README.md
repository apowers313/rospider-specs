# Software

The robot's computer runs two systems, one inside the other: its own Ubuntu, which starts everything, and a Docker container in which
ROS 2 and the robot's programs run. They are kept apart because they are different releases: the computer has Ubuntu 18.04, the
container Ubuntu 22.04 with ROS 2 Humble. So the first question with every command is where to type it. A
ROS command works only in the container, and a command that starts, stops or shuts down the robot belongs on the computer.

After power-on nobody has to log in. Ubuntu starts its services, one of them runs the script `start_node.sh`, the script restarts
Docker and with it the container, and there one launch file starts all the robot's programs. If a link of this chain fails, all that follows it is
missing, and the robot does not move. The control board runs a program of its own beside all this, its firmware. The drawing shows the chain.

```mermaid
flowchart TB
  power[Power switch] --> computer
  subgraph computer [Computer: Ubuntu 18.04]
    ubuntu[Kernel and services] --> script[Script start_node.sh]
    subgraph container [Container: Ubuntu 22.04]
      launch[Launch file] --> programs[The robot's programs]
    end
    script --> container
  end
  power --> firmware[Firmware of the control board]
  programs <-- "serial packets" --> firmware
```

- To see every layer at once, read [software stack](software-stack.md).
- To follow or change what happens at power-on, read [start-up](startup.md) and [scripts](scripts.md), which covers every script in Ubuntu
  and in the container.
- To get a shell in which ROS 2 works, read [the container](container.md#getting-a-shell-with-ros-ready).
- To stop, restart, shut down or save the robot, read [operations](operations.md).
- To log in, or to bring the robot into your own network, read [network](network.md); to change what a program starts with,
  [configuration](configuration.md); to change the passwords, [accounts and security](accounts-and-security.md).

The pages stand in the order in which you can read them through. The first group climbs the chain of the drawing, from the memory that the
computer starts from to the firmware. The second group is for work with a robot that runs.

<!-- BEGIN GENERATED index part=software -->
## From power-on to the last program

- [Software stack](software-stack.md) -- All of the robot's software on one page -- the layers from start-up code to the maker's programs, which of the two systems each runs on, who made it, and where to read more.
- [Storage and boot](storage-and-boot.md) -- The computer's memory devices and what is stored where -- which one holds the running system, the partitions, swap, what the computer starts from, how to start another system from a second card, what happens without a card, what to check after a loss of power, and what a backup must hold.
- [Operating system](operating-system.md) -- The computer's own operating system -- release, kernel and board support software, the commands to inspect it, why it last restarted, the power mode, the packages worth knowing, updates, and a newer system in its place.
- [Start-up](startup.md) -- What happens between switching the robot on and all of its programs running -- how to tell that it is ready, the chain from the first service to the last program, each step in order, and which file starts what.
- [Systemd services](systemd-services.md) -- The background services on the computer -- what each one carries, which you can stop, the commands to control them, the stock ones that matter, and the ones that do nothing here.
- [The container](container.md) -- The Docker container in which ROS 2 and all of the robot's programs run -- how to get a shell in it, how it is set up, what the maker added to the official ROS image, and what is lost when it is made again.
- [Scripts on the computer and in the container](scripts.md) -- The scripts that run on the computer (Ubuntu) and in the container -- what starts each one, what it does, whether it can move the robot, where the file is, and where to read how to write it again.
- [The maker's ROS 2 workspace](ros2-workspace.md) -- The maker's ROS 2 packages and those from others -- what each does, how to build them, whether their source is public and under which license, and which libraries exist only compiled.
- [The control board's firmware](control-board-firmware.md) -- The program inside the control board -- what it does by itself, which commands it carries out, the file the maker publishes, how it would be written to the board, and where related source code is.

## Run it and set it up

- [Network](network.md) -- How to reach the robot over Wi-Fi or by cable -- its own hotspot, joining a home network, finding its address, what the network light shows, the network settings and the two ports for your own programs.
- [Operations](operations.md) -- How to stop, start, shut down, back up and restore the robot -- as exact commands with what they do and how to undo them; also how to restart one program, cure the camera, recover from a fault and save the robot's state.
- [Configuration](configuration.md) -- The files, switches and variables that set the robot up -- how to change one and undo it, what each one changes, which copy wins when there are several, and the stable device names.
- [Accounts and security](accounts-and-security.md) -- How to protect the robot -- what to do first, how to change the passwords, which programs send data to outside companies, and when support for its software ends.
<!-- END GENERATED -->
