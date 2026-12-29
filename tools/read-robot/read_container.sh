#!/bin/bash
# Reads the state of the robot's ROS 2 container for this spec. Runs inside the container as
# the normal user, with the robot's ROS environment already loaded. It only reads: nothing is
# written, no topic is published, no service of the robot's programs is called except the
# standard parameter services that "ros2 param dump" uses, no serial port is opened, and
# values of variables whose names look like keys or passwords are masked.
#
# Used through read_robot.sh, which pipes this file over SSH and splits the output into one
# file per "@@@ name" line. The raw output holds private values: clean it as CONTRIBUTING.md
# says before any of it goes into evidence/.

c() {   # c <file name> <command line>
  printf '\n@@@ %s\n$ %s\n' "$1" "$2"
  timeout "${T:-90}" bash -c "$2" < /dev/null 2>&1
}
MASK='s/^([^=]*(KEY|TOKEN|SECRET|PASSW|APPID|API)[^=]*)=.*/\1=<masked>/I'
WS=~/ros2_ws

# ---- the container itself
c container-system 'cat /etc/os-release; echo; uname -a; echo; echo "shell: $SHELL"; date -u +%FT%TZ; echo; ls -la /'
c container-environment "env | sort | sed -E '$MASK'"
c container-home 'find ~ -maxdepth 2 -not -path "*/.cache/*" -not -path "*/.local/share/*" -printf "%M %u %s %TY-%Tm-%Td %p\n" 2>/dev/null | sort -k5 | head -600'
c container-shell-setup 'for f in ~/.zshrc ~/.bashrc ~/.typerc ~/.profile; do [ -f "$f" ] || continue; echo "### $f ($(wc -l < "$f") lines; comment lines and lines that name a key or password are left out)"; grep -v -i -E "key|token|secret|passw|appid|api" "$f" | grep -v -E "^\s*(#|$)"; echo; done'
c container-stop-script 'ls -la ~/.stop_ros.sh ~/*.sh 2>&1; echo; cat ~/.stop_ros.sh 2>&1'
c container-processes 'ps -eo pid,ppid,user,lstart,etime,rss,args --forest'
c container-packages 'dpkg-query -W -f="\${Package}\t\${Version}\t\${Architecture}\t\${db:Status-Abbrev}\n"'
c container-package-sources 'grep -rhv "^#" /etc/apt/sources.list /etc/apt/sources.list.d/ 2>/dev/null | grep -v "^$"'
c container-python 'python3 --version; echo; pip list --format=freeze 2>/dev/null; echo; for m in cv2 numpy torch tensorrt onnxruntime mediapipe ultralytics rclpy serial; do python3 -c "import $m; print(\"$m\", getattr($m, \"__version__\", \"present\"))" 2>&1 | tail -1; done'
c container-optional-software 'ls /opt /opt/ros /usr/local /usr/local/lib 2>&1; ls -d /usr/local/cuda* 2>&1'
T=300 c container-models 'find / -xdev \( -name "*.engine" -o -name "*.onnx" -o -name "*.pt" -o -name "*.trt" -o -name "*.tflite" -o -name "*.pb" -o -name "*.task" -o -name "*.caffemodel" \) -not -path "/proc/*" -not -path "/usr/lib/python3/*" -printf "%s\t%p\n" 2>/dev/null | sort -k2 | head -300'
c container-compiled-libraries 'find ~ /usr/local/lib -maxdepth 8 -name "*.so*" -not -path "*/install/*" -not -path "*/build/*" -not -path "*/site-packages/*" -not -path "*/dist-packages/*" -printf "%s\t%p\n" 2>/dev/null | sort -k2 | head -300'

# ---- the maker's workspace
c workspace-folders 'find '"$WS"'/src -maxdepth 3 -type d -not -path "*/.git*" | sort'
c workspace-packages 'cd '"$WS"' && colcon list --base-paths src 2>&1'
c workspace-package-manifests 'cd '"$WS"'/src && python3 - <<"PY"
import glob, re
for path in sorted(glob.glob("**/package.xml", recursive=True)):
    text = open(path, errors="replace").read()
    def tag(name):
        return [re.sub(r"\s+", " ", m).strip() for m in re.findall(r"<%s[^>]*>(.*?)</%s>" % (name, name), text, re.S)]
    depends = sorted(set(tag("depend") + tag("exec_depend") + tag("build_depend")))
    print("%s\tname=%s\tversion=%s\tlicense=%s\tbuild_type=%s\tdescription=%s\tdepends=%s" % (
        path, ",".join(tag("name")), ",".join(tag("version")), ",".join(tag("license")),
        ",".join(tag("build_type")), (tag("description") or [""])[0][:160], ",".join(depends)))
PY
'
T=300 c workspace-file-hashes 'cd '"$WS"'/src && find . -type f -not -path "*/.git/*" -not -name "*.pyc" -size -8M -print0 | sort -z | xargs -0 sha256sum'
c workspace-file-sizes 'cd '"$WS"'/src && find . -type f -not -path "*/.git/*" -not -name "*.pyc" -printf "%s\t%p\n" | sort -k2'
c workspace-launch-files 'cd '"$WS"'/src && find . \( -name "*launch*.py" -o -name "*.launch.xml" -o -name "*.launch.yaml" \) -not -path "*/.git/*" | sort'
c workspace-settings-files 'cd '"$WS"'/src && find . \( -name "*.yaml" -o -name "*.yml" -o -name "*.json" -o -name "*.xml" -o -name "*.urdf" -o -name "*.xacro" -o -name "*.rviz" -o -name "*.d6a" -o -name "*.sqlite*" -o -name "*.db" \) -not -path "*/.git/*" -not -name package.xml -printf "%s\t%p\n" | sort -k2'
c workspace-install 'ls '"$WS"'/install 2>&1'

# ---- ROS 2 as installed
c ros-packages 'ros2 pkg list'
T=240 c ros-executables 'ros2 pkg executables'
c ros-interfaces 'ros2 interface list'
c ros-doctor 'ros2 doctor --report 2>&1 | head -300'

# ---- ROS 2 as running (read-only)
c ros-nodes 'ros2 daemon status; ros2 node list'
c ros-topics 'ros2 topic list -t'
c ros-services 'ros2 service list -t'
c ros-actions 'ros2 action list -t'
T=600 c ros-parameters 'for n in $(ros2 node list | sort -u); do echo "##### $n"; timeout 20 ros2 param dump "$n" 2>&1; done'
# ---- what was installed on top of the base system, and where third-party code came from
c container-manual-packages 'apt-mark showmanual | sort'
c container-install-history 'ls -la /var/log/apt/ /var/log/dpkg.log* 2>&1; echo; zcat -f $(ls -tr /var/log/apt/history.log* 2>/dev/null) 2>/dev/null | grep -E "^(Start-Date|Commandline|Requested-By|Install|Upgrade|Remove|Purge|End-Date)" | cut -c1-3000'
c container-install-log 'zcat -f $(ls -tr /var/log/dpkg.log* 2>/dev/null) 2>/dev/null | awk "\$3==\"install\" || \$3==\"upgrade\" || \$3==\"remove\" {print \$1, \$3, \$4, \$5, \$6}" | head -6000'
c container-python-added 'for d in /usr/local/lib/python3*/dist-packages ~/.local/lib/python3*/site-packages; do [ -d "$d" ] || continue; echo "### $d ($(ls "$d" | wc -l) entries)"; pip list --format=freeze --path "$d" 2>/dev/null; echo; done;'
c container-pip-settings 'pip config list 2>&1; ls -la /etc/pip.conf ~/.pip ~/.config/pip 2>&1'
c container-package-keys 'ls -la /etc/apt/sources.list.d/ /etc/apt/trusted.gpg.d/ /usr/share/keyrings 2>&1 | head -80; echo; ls /etc/ros/rosdep/sources.list.d 2>&1'
T=900 c container-folder-sizes 'du -sh /home/ubuntu/* /home/ubuntu/.[a-zA-Z]* /opt/* /usr/local/* 2>/dev/null | sort -h | tail -22'
c third-party-workspaces 'for ws in ~/third_party_ros2/*; do echo "## $ws"; ls "$ws"; ls "$ws/src" 2>/dev/null | sed "s/^/   src: /"; done; echo; find ~/third_party_ros2 -maxdepth 6 -name package.xml 2>/dev/null | sort'
c third-party-manifests 'cd ~/third_party_ros2 && python3 - <<"PY"
import glob, re
for path in sorted(glob.glob("*/src/**/package.xml", recursive=True)):
    text = open(path, errors="replace").read()
    def tag(name):
        return [re.sub(r"\s+", " ", m).strip() for m in re.findall(r"<%s[^>]*>(.*?)</%s>" % (name, name), text, re.S)]
    urls = re.findall(r"<url[^>]*>(.*?)</url>", text, re.S)
    print("%s\tname=%s\tversion=%s\tlicense=%s\tbuild_type=%s\turls=%s\tdescription=%s" % (
        path, ",".join(tag("name")), ",".join(tag("version")), ",".join(tag("license")), ",".join(tag("build_type")),
        ",".join(u.strip() for u in urls), (tag("description") or [""])[0][:160]))
PY
'
c source-origins 'for g in $(find ~ /opt -maxdepth 7 -name .git 2>/dev/null | sort); do d=$(dirname "$g"); echo "## $d"; git -C "$d" remote -v 2>&1 | sed -E "s#//[^@/ ]*@#//<masked>@#"; git -C "$d" log -1 --format="head %H %cd %s" --date=short 2>&1 | cut -c1-160; git -C "$d" status --short 2>/dev/null | wc -l | sed "s/^/changed or untracked files: /"; done'
T=300 c third-party-file-hashes 'cd ~/third_party_ros2 && find . -path "*/src/*" -type f -not -path "*/.git/*" -not -name "*.pyc" -size -8M -print0 | sort -z | xargs -0 sha256sum'
c container-done 'date -u +%FT%TZ'
