# Load of the maker's programs, and the graphics processor in containers, 2026-12-29

- `load-of-the-programs.txt`: what the maker's programs use of processor and memory while the robot is idle.
- `graphics-processor-in-containers.txt`: a small CUDA program on the computer's own system, in the maker's container as shipped, in the same container with the library
  files supplied, and in two fresh containers.
- `cost-of-the-container.txt`: a small test program on the computer's own system and in the maker's container, and what Docker's own programs use.
- `programs-after-20-hours.txt`: the age of the programs in the container and the list of ROS 2 nodes, an hour later than the other readings.

The maker's system had been running for about 19 hours, with the maker's programs started by it. The computer had a supply of its own and the main power switch was off, so
the servos had no power and nothing moved. One robot, one day.

**How the processor share is worked out.** The container's counter rose by 3500 ticks in programs and 652 in the kernel, 4152 together, in 20 seconds. One core gives 2000 ticks in that
time, so the programs used 2.1 of the 4 cores. `docker stats` showed 214 percent at one moment, which says the same.

**Three figures for the memory.** They differ because they count different things. `docker stats` gives 1.37 GiB, kept copies of files included. The container's own count of what its programs hold is
771,780,608 bytes, which is 772 MB. The sizes of its 29 processes added up give 952 MB (in units of 1,048,576 bytes), because parts that several programs share are counted for each. In the swap were another 377 MB.

**The test program for the cost of the container.** One C program, compiled on the robot's computer with `gcc -O2 -static`, so the same file ran on both sides. It was run 15 times on each side, in turn, while the maker's programs ran. It timed five things:

- `compute_ms`: 30 million multiplications and additions of fractional numbers, all together;
- `syscall_ns`: one call of the kernel (`getppid`), the mean of 500,000;
- `page_fault_ns`: the first write to a fresh memory page of 4 KiB, the mean over 32 MiB;
- `memcpy_ms`: copying 32 MiB, the mean of 5 copies;
- `message_roundtrip_us`: a message of 1024 bytes to a second process and back over a pair of local sockets, the mean of 10,000. ROS 2 was not part of it.

The smallest of 15 values is the one least disturbed by the other programs, the median the one to expect beside them. Only these two were kept, not the single values. Docker's own programs rose by 1 tick in 20 seconds, which is 0.05 percent of a core.

**The programs after 20 hours.** The count 30 includes the heading line of `ps`, so 29 processes were older than an hour. An hour before, at 16:15 UTC, the container held 29 processes too (`load-of-the-programs.txt`), so none of them had ended since.
The count 33 includes the warning line, so there were 32 different names; `sort | uniq` had removed the double ones. The [list read at 00:16 UTC](../2026-12-29-computer-and-container/ros-nodes.txt), about 3 hours after the same start, has 43 names, and the same 32 different ones. Two of them end in random letters that are new at every start, and those agree as well.
At the first, short query the helper process of the `ros2` command had only just been started: half a minute later it was 9 seconds old. Docker's "22 hours" is longer than the computer's 19:53, most likely because the clock was put forward after the start.

What this does not show: the load while the robot walks or while an app mode runs, and the load with the servos under power. Neither PyTorch nor OpenCV nor TensorRT was tried on the graphics processor. Why the container is slower in some of the tests was not
looked into, and no ROS 2 message was timed. Whether all programs last as long while the robot is in use was not seen.

Cleaned as CONTRIBUTING.md says.
