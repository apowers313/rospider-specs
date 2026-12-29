# Walks of 2026-12-28

Extracts from three recordings of the examined robot. It stood on an indoor floor, ran on its battery with the maker's programs as
started at power-on, and walked ahead, turned round and walked back. A program sent the messages on `/controller/traveling`;
`ros2 bag record` ran on the robot's computer. The recordings themselves are not published.

- `leg-commands.csv`: what the walking program sent to the leg servos for a stance, one step ahead and one step of turning.
- `leg-command-timing.txt`: the time between two such messages.
