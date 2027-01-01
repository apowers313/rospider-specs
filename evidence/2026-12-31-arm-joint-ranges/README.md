# How far the joints of the arm turned, 2026-12-31

Each tilt joint of the arm, the wrist and the empty gripper were turned by their own servos toward both ends. The turntable reached its ends in ordinary use.

- `motor-test.csv`: for servos 20 to 24 the farthest position ordered and the farthest position reported at each end, in counts.
- `motor-test-output.txt`: what the program printed, in degrees from count 500. In the first run it ended early because servo 19 had reached 58 degrees C.
- `turntable-and-gripper.csv`: the ends of a turn of servo 19 to both sides, and of two later openings of the gripper.
- `positions-without-holding-force.txt`: where the joints lay in four readings with no servo holding; the first is of 2026-12-30.

State of the robot: on its battery, without a microphone array on the top plate, jaws empty. During the motor test it lay on the floor with its legs without holding force;
for the turntable and the later openings of the gripper it stood. Another system than the maker's ran on the computer, and another program than the maker's held the serial port
of the control board.

How the tables were worked out: the program of the motor test wrote down every packet on the serial line, and the table holds the extreme values of the orders (serial servo
command 0x01) and of the answers to the question for the position (0x05). Orders went on in steps of at most 2.5 degrees until the servo stayed
more than 7 degrees behind (servo 21: 12), or until 117 degrees from count 500. The second table comes from another program's recording of orders and answers, 30 times a second.

Two positions belong to the high end of servo 20. It reported 923 at the moment at which it was found held back. Then the program took the order back to that
place, and the servo came to rest at 919 (100.6 degrees in the output).

In both text files the joints of the arm are named by the ID of their servo, `servo_19` to `servo_23`, and the gripper is `servo_24`.
In `positions-without-holding-force.txt` the other names begin with the leg (`lf` left front, `lm` left middle, `lr` left rear, `rf`, `rm`, `rr` on the right). Degrees
count from 500, 0.24 degrees a count. Plus means more counts at the arm, a raised upper leg, a foot turned outward at the knee, and a hip turned counterclockwise as seen from above.
So 121.9 degrees at the left front upper leg is count -8, and -91.2 at the left middle knee is count 880.

What it does not show: what held servo 20 back, because nobody looked; whether both fingers of the gripper moved together above 700 counts, because a servo reports only its own shaft; how
wide the jaws stood; and whether a cable was tight. One robot, each end once.

Cleaned as CONTRIBUTING.md says.
