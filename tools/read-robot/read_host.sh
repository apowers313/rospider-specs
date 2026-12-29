#!/bin/bash
# Reads the state of the robot's computer for this spec. Runs on the Jetson itself, outside the
# container, as the normal user. It only reads: no sudo, nothing written, no serial port opened,
# no ROS command sent, no password file, key or shell history read.
#
# Used through read_robot.sh, which pipes this file over SSH and splits the output into one
# file per "@@@ name" line. The raw output holds private values (addresses, serial numbers,
# network names): clean it as CONTRIBUTING.md says before any of it goes into evidence/.

c() {   # c <file name> <command line>
  printf '\n@@@ %s\n$ %s\n' "$1" "$2"
  timeout "${T:-60}" bash -c "$2" < /dev/null 2>&1
}
show() { for f in "$@"; do [ -r "$f" ] && printf '%s: %s\n' "$f" "$(tr '\0' ' ' < "$f" 2>/dev/null | head -c 400)"; done; }
export -f show

# ---- the board
c board-device-tree 'cd /proc/device-tree && show model compatible nvidia,dtsfilename nvidia,dtbbuildtime nvidia,boardids nvidia,proc-boardid nvidia,pmu-boardid nvidia,fastboot-usb-vid; echo; echo "plugin-manager ids:"; ls chosen/plugin-manager/ids 2>&1; echo; show chosen/plugin-manager/cvm chosen/plugin-manager/cvb chosen/plugin-manager/configs/* 2>/dev/null | head -40'
c board-release 'cat /etc/nv_tegra_release; echo; cat /etc/nv_boot_control.conf 2>&1; echo; dpkg-query -W "nvidia-l4t-*" 2>&1; dpkg-query -W nvidia-jetpack 2>&1'
c board-jetson-release 'jetson_release -v 2>&1 || jetson_release 2>&1; jtop --version 2>&1'
c cpu 'lscpu; echo; cat /proc/cpuinfo; echo; echo "online: $(cat /sys/devices/system/cpu/online)"; for g in /sys/devices/system/cpu/cpu[0-9]*/cpufreq; do printf "%s governor=%s now=%s min=%s max=%s\n" "$g" "$(cat $g/scaling_governor)" "$(cat $g/scaling_cur_freq)" "$(cat $g/scaling_min_freq)" "$(cat $g/scaling_max_freq)"; done'
c memory 'free -m; echo; head -8 /proc/meminfo; echo; swapon --show; echo; zramctl 2>&1'
c power-mode 'nvpmodel -q 2>&1; echo; grep -E "^< POWER_MODEL|^< PM_CONFIG" /etc/nvpmodel.conf 2>&1'
c regulators 'for r in /sys/class/regulator/regulator.*; do printf "%s name=%s state=%s microvolts=%s type=%s users=%s\n" "$(basename $r)" "$(cat $r/name 2>/dev/null)" "$(cat $r/state 2>/dev/null)" "$(cat $r/microvolts 2>/dev/null)" "$(cat $r/type 2>/dev/null)" "$(cat $r/num_users 2>/dev/null)"; done'
c platform-devices 'ls /sys/bus/platform/devices; echo; echo "spi:"; ls /sys/bus/spi/devices 2>&1; echo; echo "gpio chips:"; for g in /sys/class/gpio/gpiochip*; do printf "%s label=%s base=%s ngpio=%s\n" "$(basename $g)" "$(cat $g/label)" "$(cat $g/base)" "$(cat $g/ngpio)"; done'
c i2c-buses 'i2cdetect -l 2>&1 || /usr/sbin/i2cdetect -l 2>&1'
c pci 'lspci -nn 2>&1; echo; lspci -k 2>&1'
c usb-devices 'usb-devices 2>&1'
c network-hardware 'for i in /sys/class/net/*; do printf "%s driver=%s type=%s speed=%s\n" "$(basename $i)" "$([ -e $i/device/driver ] && basename $(readlink $i/device/driver))" "$(cat $i/type)" "$(cat $i/speed 2>/dev/null)"; done; echo; for i in eth0 wlan0; do ethtool -i $i 2>&1; echo; done; iw list 2>&1 | head -120'
c displays 'for d in /sys/class/drm/*; do printf "%s status=%s\n" "$(basename $d)" "$(cat $d/status 2>/dev/null)"; done; cat /etc/X11/default-display-manager 2>&1; systemctl get-default; ls /usr/share/xsessions 2>&1'
c kernel 'uname -a; cat /proc/version; echo; zcat /proc/config.gz 2>/dev/null | grep -E "^CONFIG_(PREEMPT[A-Z_]*|HZ|CAN|SPI_SPIDEV|I2C_CHARDEV|USB_ACM|USB_SERIAL_CH341|IIO|OVERLAY_FS|CGROUPS|NAMESPACES)="; echo; cat /etc/modules 2>&1; ls /etc/modules-load.d 2>&1'
c kernel-command-line 'cat /proc/cmdline'
c kernel-messages 'dmesg 2>&1'

# ---- storage and start-up
c storage 'lsblk -o NAME,SIZE,TYPE,FSTYPE,RO,RM,MODEL; echo; lsblk -o NAME,PARTLABEL,SIZE /dev/mmcblk0 2>&1; echo; for d in /sys/block/mmcblk*/device; do printf "%s name=%s type=%s manfid=%s oemid=%s date=%s hwrev=%s fwrev=%s\n" "$d" "$(cat $d/name)" "$(cat $d/type)" "$(cat $d/manfid)" "$(cat $d/oemid)" "$(cat $d/date)" "$(cat $d/hwrev 2>/dev/null)" "$(cat $d/fwrev 2>/dev/null)"; done; echo; df -hT /; echo; cat /etc/fstab; echo; findmnt -n -o SOURCE,TARGET,FSTYPE,OPTIONS /'
c boot-files 'ls -la /boot /boot/extlinux 2>&1; echo; cat /boot/extlinux/extlinux.conf 2>&1'
c start-up-timing 'systemd-analyze 2>&1; echo; systemd-analyze blame --no-pager 2>&1 | head -40; echo; systemd-analyze critical-chain --no-pager 2>&1'

# ---- operating system and packages
c operating-system 'cat /etc/os-release; echo; lsb_release -a 2>&1; echo; timedatectl 2>&1; echo; locale; echo; date -u +%FT%TZ; date; echo "up since $(uptime -s)"'
c packages 'dpkg-query -W -f="\${Package}\t\${Version}\t\${Architecture}\t\${db:Status-Abbrev}\n"'
c packages-other 'echo "manually marked: $(apt-mark showmanual | wc -l)"; echo; snap list 2>&1; echo; python3 --version 2>&1; python --version 2>&1; echo; pip3 list 2>/dev/null; echo; ls /opt /opt/ros 2>&1; echo; ls /usr/local/bin /usr/local/lib 2>&1 | head -80'
c package-sources 'grep -rhv "^#" /etc/apt/sources.list /etc/apt/sources.list.d/ 2>/dev/null | grep -v "^$"'
c nvidia-libraries 'dpkg-query -W 2>/dev/null | grep -i -E "cuda|cudnn|tensorrt|nvinfer|opencv|vpi|deepstream|visionworks|gstreamer1.0-plugins-(good|bad)|nvidia-container|docker|containerd"'

# ---- services and what runs
c services 'systemctl list-units --type=service --all --no-pager --no-legend'
c service-files 'systemctl list-unit-files --no-pager --no-legend'
c service-timers 'systemctl list-timers --all --no-pager'
c service-failed 'systemctl --failed --no-pager'
c service-local-units 'ls -la /etc/systemd/system /etc/systemd/system/multi-user.target.wants 2>&1; for f in /etc/systemd/system/*.service /etc/systemd/system/*.timer; do [ -f "$f" ] && [ ! -L "$f" ] && { echo; echo "### $f"; cat "$f"; echo "--- state:"; systemctl show "$(basename "$f")" -p ActiveState,SubState,UnitFileState,MainPID,ExecMainStartTimestamp,Restart,User --no-pager; }; done'
c autostart 'ls -la ~/.config/autostart /etc/xdg/autostart 2>&1; for f in ~/.config/autostart/*.desktop; do [ -f "$f" ] && { echo "### $f"; cat "$f"; }; done; echo; echo "### /etc/rc.local"; cat /etc/rc.local 2>&1; echo; echo "### crontab"; crontab -l 2>&1; ls /etc/cron.d /etc/cron.daily /etc/cron.hourly 2>&1; echo; ls -la /etc/profile.d'
c processes 'ps -eo pid,ppid,user,lstart,etime,rss,args --forest'
c listening-ports 'ss -H -tulnp 2>&1'
c device-rules 'ls -la /etc/udev/rules.d/; for f in /etc/udev/rules.d/*.rules; do echo; echo "### $f"; cat "$f"; done'
c accounts 'getent passwd | awk -F: "(\$3>=1000 && \$3<65000) || \$3==0 {print \$1\":\"\$3\":\"\$4\":\"\$6\":\"\$7}"; echo; id; echo; getent group sudo docker i2c gpio dialout video audio tty jtop'
c home-folder 'find ~ -maxdepth 2 -not -path "*/.cache/*" -not -path "*/.local/share/*" -printf "%M %u %s %TY-%Tm-%Td %p\n" 2>/dev/null | sort -k5 | head -600'
c home-scripts 'cd ~ && find . -maxdepth 4 \( -name "*.py" -o -name "*.sh" -o -name "*.service" \) -not -path "./.cache/*" -not -path "./.local/*" -not -path "./docker/tmp/*" -not -path "./.config/*" -not -path "./.nx/*" -printf "%s\t%TY-%Tm-%Td\t%p\n" 2>/dev/null | sort -k3 | head -300'
c remote-desktop 'dpkg-query -W nomachine x11vnc vino "tigervnc*" xrdp 2>&1'

# ---- network (private values: raw only)
c network 'ip -br link; echo; ip -br addr; echo; ip route; echo; nmcli -t -f NAME,TYPE,DEVICE,AUTOCONNECT con show 2>&1; echo; nmcli -t dev status 2>&1; echo; cat /etc/hostname; echo; cat /etc/hosts'

# ---- Docker
c docker 'docker version 2>&1; echo; docker info 2>&1; echo; cat /etc/docker/daemon.json 2>&1'
c docker-images 'docker images --digests --no-trunc 2>&1; echo; docker ps -a --no-trunc --format "{{json .}}" 2>&1; echo; docker volume ls 2>&1; echo; docker network ls 2>&1; echo; docker system df 2>&1'
c docker-container 'docker inspect rospider 2>&1'
c docker-image 'docker image inspect ros:humble 2>&1'
c docker-image-history 'docker history --no-trunc --format "{{.CreatedAt}}\t{{.Size}}\t{{.CreatedBy}}\t{{.Comment}}" ros:humble 2>&1'
# ---- how the running container differs from its image
c container-size 'docker ps -s --format "{{.Names}}\t{{.Image}}\t{{.Size}}\t{{.Status}}\t{{.RunningFor}}"; echo; docker inspect rospider --format "created {{.Created}} image {{.Image}} driver {{.GraphDriver.Name}}"'
T=600 c container-changed-files 'docker diff rospider'
c host-done 'date -u +%FT%TZ'
