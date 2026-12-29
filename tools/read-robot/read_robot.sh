#!/bin/sh
# Reads the robot's computer and its ROS 2 container over SSH and saves the raw output on
# this machine, one file per reading. Nothing is written on the robot and nothing is sent to
# its motors; see the first lines of the three scripts beside this one for what they avoid.
#
#   sh tools/read-robot/read_robot.sh <ssh host> <output folder outside this repository>
#
# The output is RAW: it holds addresses, serial numbers and network names. Keep it out of
# this repository and clean it as CONTRIBUTING.md says before any of it becomes evidence.
set -eu
robot=${1:?give the SSH host of the robot}
out=$(realpath -m "${2:?give an output folder outside this repository}")
here=$(cd "$(dirname "$0")" && pwd)
repo=$(realpath "$here/../..")
case "$out/" in "$repo"/*) echo "the output folder must be outside the spec repository" >&2; exit 2;; esac
mkdir -p "$out"
box='docker exec -i -u ubuntu -w /home/ubuntu rospider /bin/zsh -c'   # the container, with its ROS environment

split() {   # one file per "@@@ name" line
  awk -v dir="$out" '/^@@@ /{ if (f) close(f); f = dir "/" $2 ".txt"; next } f { print > f }'
}
ssh "$robot" 'bash -s' < "$here/read_host.sh" | split
ssh "$robot" "$box 'source ~/.zshrc >/dev/null 2>&1; exec python3 - --seconds 8'" < "$here/read_ros_graph.py" > "$out/ros-graph.json"
ssh "$robot" "$box 'source ~/.zshrc >/dev/null 2>&1; exec bash -s'" < "$here/read_container.sh" | split
for f in host-done.txt container-done.txt; do [ -s "$out/$f" ] || { echo "incomplete: $f is missing" >&2; exit 1; }; done
{
  echo "finished $(date -u +%FT%TZ)"
  (cd "$here" && sha256sum read_host.sh read_container.sh read_ros_graph.py)
} > "$out/README.txt"
echo "$(ls "$out" | wc -l) files in $out"
