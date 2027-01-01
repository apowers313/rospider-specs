# The robot's camera library loaded on Ubuntu 24.04 and 26.04, 2026-12-29

`library-loads.txt` holds what two fresh containers printed, one of Ubuntu 24.04 and one of Ubuntu 26.04. In each of them the library 1.1.22 of the examined robot, copied out of
the robot's own container, was loaded into Python. Lines about other tests in the same containers are left out.

State of the robot: not moving. The computer ran the maker's system with its kernel 4.9.337 and the maker's programs, and was on its own supply.

What it shows: no library was reported as `not found`, and `loads` was printed on both.

What it does not show: a picture. Nothing was asked of the library, and the camera stayed with the maker's driver.

Cleaned as CONTRIBUTING.md says.
