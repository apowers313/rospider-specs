# How far the leg joints turned with the feet in the air, 2026-12-30

Which positions the 18 leg servos reported while each leg joint was turned, first by hand and then by its own servo.

- `positions-reached.csv`: for each servo the lowest and the highest position in counts, by hand and by motor.
- `motor-test-output.txt`: what the program printed during the turn by motor, in degrees. Its last line says that no joint was held back.

State of the robot: the body sat on a metal box with the feet in the air, on its battery (11.4 to 11.5 V). Another system than the maker's ran on the
computer, and another program than the maker's held the serial port of the control board. By hand, all 18 servos were without holding force. By motor, one leg
at a time held and one joint at a time turned, in steps of at most 5 degrees. The program took a joint for held back when it stayed more than 4 degrees behind its order.

How the table was worked out: the program wrote down every packet on the serial line with its time. The table holds the smallest and the largest answer to the
question for a servo's position (serial servo command 0x05). The printed degrees count from 500, 0.24 degrees a count. For the upper leg, plus means
raised. For the knee, minus means that the foot goes inward. For the hip, plus means counterclockwise as seen from above.

What it does not show: the ends of travel. The person who turned the joints did not press them to their ends, and the motor was sent only through the angles that
standing up and a step need. The upper end of a knee is mostly the place where that knee was found. Not every combination of two joints was tried. One robot, each joint once.

Cleaned as CONTRIBUTING.md says.
