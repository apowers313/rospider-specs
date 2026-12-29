#!/usr/bin/env python3
"""Turn a raw reading made by read_robot.sh into evidence that may be published.

    python3 tools/read-robot/clean_reading.py <raw folder> <evidence folder> --date YYYY-MM-DD --state "<state of the robot>"
    python3 tools/read-robot/clean_reading.py --self-test

Only the readings named in PUBLISH are written; every other raw file stays private, because it
holds the owner's network, or text of the maker's own files, which this spec describes and
never copies. In what is written, hardware addresses, network addresses, serial numbers,
unique identifiers, values of settings that look like keys or passwords, and every word of the
repository's .private-words file are replaced by a placeholder. tools/build.py checks the
result again. Read the output yourself before you commit it: this script cannot know every
private thing.
"""
import json
import os
import re
import sys

# raw file name (without .txt) -> what the reading is
PUBLISH = {
    "board-device-tree": "How the computer identifies itself in its device tree",
    "board-release": "NVIDIA system release and its packages",
    "cpu": "Processor",
    "memory": "Memory and swap",
    "power-mode": "Power mode of the computer",
    "regulators": "Voltage regulators the kernel reports",
    "platform-devices": "Devices built into the processor and board that the kernel lists",
    "i2c-buses": "I2C buses",
    "pci": "PCI devices",
    "usb-devices": "USB devices",
    "network-hardware": "Network interfaces and their drivers",
    "displays": "Display outputs and desktop",
    "kernel": "Kernel version and selected settings",
    "storage": "Storage devices, partitions and file systems",
    "start-up-timing": "Start-up time of the computer's own system",
    "operating-system": "Operating system release, clock and locale",
    "packages": "Every package installed on the computer's own system",
    "packages-other": "Software installed outside the package system",
    "package-sources": "Package sources of the computer's own system",
    "nvidia-libraries": "NVIDIA, container and vision libraries installed",
    "service-timers": "Timers",
    "remote-desktop": "Remote desktop software installed",
    "hardware-inventory": "Sensing hardware the computer can see",
    "container-system": "The container's operating system and top folder",
    "container-packages": "Every package installed in the container",
    "container-package-sources": "Package sources of the container",
    "container-python": "Python and its packages in the container",
    "container-optional-software": "Software under /opt and /usr/local in the container",
    "container-models": "Trained model files in the container, by name and size",
    "container-compiled-libraries": "Compiled libraries outside the package system in the container",
    "container-size": "Size of the container and of what was written in it since it was created",
    "container-manual-packages": "Packages somebody installed in the container on purpose",
    "container-python-added": "Python packages added in the container outside the package system",
    "container-folder-sizes": "Sizes of the folders the maker added in the container",
    "third-party-workspaces": "Workspaces of third-party ROS 2 packages in the container",
    "third-party-manifests": "Name, version, license and home page of each third-party workspace package",
    "third-party-file-hashes": "SHA-256 of every source file in the third-party workspaces",
    "workspace-folders": "Folders of the maker's workspace",
    "workspace-packages": "Packages of the maker's workspace",
    "workspace-package-manifests": "Name, version, license and dependencies of each workspace package",
    "workspace-file-hashes": "SHA-256 of files in the workspace sources",
    "workspace-file-sizes": "Sizes of files in the workspace sources",
    "workspace-launch-files": "Launch files in the workspace",
    "workspace-settings-files": "Settings and description files in the workspace",
    "workspace-install": "Installed packages of the workspace",
    "ros-packages": "Every ROS 2 package the container can find",
    "ros-executables": "Every program a ROS 2 package offers",
    "ros-interfaces": "Every message, service and action type",
    "ros-nodes": "Nodes running at the time of the reading",
    "ros-topics": "Topics and their types at the time of the reading",
    "ros-services": "Services and their types at the time of the reading",
    "ros-actions": "Actions and their types at the time of the reading",
    "ros-parameters": "Parameters of every running node",
    "ros-graph": "Every node, topic and service with rates and first messages (JSON)",
}

MASKS = (
    (re.compile(r"\b[0-9A-Fa-f]{2}(?:[:-][0-9A-Fa-f]{2}){5}\b"), "<hardware address>"),
    (re.compile(r"(?i)\bfe80:[0-9a-f:]*"), "<address>"),
    (re.compile(r"(?<![\dA-Za-z.+~_=-])(?<!\d:)(?:10\.\d{1,3}\.|192\.168\.(?!149\.)|169\.254\.|172\.(?:1[6-9]|2\d|3[01])\.)"
                r"\d{1,3}\.\d{1,3}(?![\dA-Za-z.+~_-])"), "<address>"),
    (re.compile(r"(?i)\b(serial(?:[ _-]?(?:number|no))?\"?\s*[=:]\s*\"?)(?!tty|0x|<)[A-Za-z0-9._-]{4,}"), r"\1<serial>"),
    (re.compile(r"(?i)\b(iSerial\s+\d+\s+)\S+"), r"\1<serial>"),
    (re.compile(r"(?i)\b(androidboot\.serialno=)\S+"), r"\1<serial>"),
    (re.compile(r"\b[0-9a-fA-F]{8}(?:-|\\x2d)[0-9a-fA-F]{4}(?:-|\\x2d)[0-9a-fA-F]{4}(?:-|\\x2d)[0-9a-fA-F]{4}(?:-|\\x2d)[0-9a-fA-F]{12}\w*"),
     "<identifier>"),
    (re.compile(r"(/media/[^/\s]+/|media-[a-z0-9]+-)[0-9A-F]{4}(?:-|\\x2d)[0-9A-F]{4}\b"), r"\1<identifier>"),   # a FAT volume
    (re.compile(r"/media/[^/\s]+/(?=<identifier>)"), "/media/"),
    (re.compile(r"/[0-9a-f]{32}(?=/|$)"), "/<identifier>"),   # a folder with a generated name
    (re.compile(r"^(d[rwxsStT-]{9}\s+)\d+(?= )"), r"\1-"),   # a folder's link count says nothing a reader needs
)
# Lines that are left out of single readings because no page needs them. The rules are not in
# this script: they are read from .private-lines beside .private-words (never committed), one rule
# per line: the name of the reading, a tab, and a regular expression; a matching line is dropped.
DROP_LINES = {}
USED = set()   # the rules that dropped at least one line, so that a rule that no longer matches is noticed

# A setting whose NAME says it holds a secret: its value is masked.
SECRET_NAME = r"(?:api[_-]?key|secret[_-]?key|access[_-]?key|private[_-]?key|[_-]key|token|secret|passw(?:or)?d|appid|app_id|api_id)"
SECRET_LINE = re.compile(r"(?i)^(\s*[\"']?[\w./-]*" + SECRET_NAME + r"[\w.-]*[\"']?\s*[:=](?!=)\s*)\S.*$")


def clean(text, private_words=(), secrets=True, name=""):
    out, skip_deeper_than = [], None
    for line in text.split("\n"):
        # The robot model is a file of the maker; a node holds its whole text as one parameter.
        if skip_deeper_than is not None:
            if line.strip() and len(line) - len(line.lstrip()) <= skip_deeper_than and re.match(r"\s*[\w./-]+:(\s|$)", line):
                skip_deeper_than = None
            else:
                continue
        model = re.match(r"(\s*)(robot_description(?:_semantic)?):", line)
        if model:
            out.append("%s%s: <the text of the maker's robot model; a maker's file, not published here>" % model.groups())
            skip_deeper_than = len(model.group(1))
            continue
        for pattern, replacement in MASKS:
            line = pattern.sub(replacement, line)
        if secrets:
            line = SECRET_LINE.sub(r"\1<masked>", line)
        for word in private_words:
            if word in line.lower():
                line = re.sub(re.escape(word), "<removed>", line, flags=re.I)
        hit = [rule for rule in DROP_LINES.get(name, ()) if rule.search(line)]
        if hit:
            USED.update(hit)
            continue
        out.append(line)
    return "\n".join(out)


def clean_json(value, private_words=(), name=""):
    """The same cleaning for a JSON value, keeping the JSON valid."""
    if isinstance(value, dict):
        return {k: clean_json(v, private_words, k) for k, v in value.items()}
    if isinstance(value, list):
        return [clean_json(v, private_words, name) for v in value]
    if isinstance(value, str):
        if re.search("(?i)" + SECRET_NAME, name):
            return "<masked>"
        return clean(value, private_words, secrets=False)
    return value


def self_test():
    assert clean_json({"key": "Hardware ID", "api_key": "abc", "a": ["x serial=AB12CD34"]}) == {
        "key": "Hardware ID", "api_key": "<masked>", "a": ["x serial=<serial>"]}
    assert clean("ids: 3448-0002-402 at /media/me/AB12-CD34") == "ids: 3448-0002-402 at /media/<identifier>"
    assert clean("pillow==10.4.0 and numpy==1.24.4") == "pillow==10.4.0 and numpy==1.24.4"
    DROP_LINES["example"] = [re.compile(r"\s\.example$")]
    listing = "drwxr-xr-x 2 ubuntu ubuntu 4096 Jan  1  2000 .example\ndrwxr-xr-x 5 ubuntu ubuntu 4096 Sep 29  2025 Pictures"
    assert clean(listing, name="example") == "drwxr-xr-x - ubuntu ubuntu 4096 Sep 29  2025 Pictures"
    assert clean("  robot_description: <?xml a\n    more text\n  use_sim_time: false") == (
        "  robot_description: <the text of the maker's robot model; a maker's file, not published here>\n  use_sim_time: false")
    assert clean("x  ./a/b/0123456789abcdef0123456789abcdef/c.dat") == "x  ./a/b/<identifier>/c.dat"
    assert clean("keyring==18.0.1") == "keyring==18.0.1" and clean("SecretStorage==2.3.1") == "SecretStorage==2.3.1"
    mac = ":".join(["0a", "1b", "2c", "3d", "4e", "5f"])
    home = ".".join(["10", "1", "2", "3"])
    assert clean("link %s inet %s/24" % (mac, home)) == "link <hardware address> inet <address>/24"
    assert clean("libx\t1:%s-1ubuntu2\tarm64" % home) == "libx\t1:%s-1ubuntu2\tarm64" % home  # a version stays
    assert clean("S:  SerialNumber=AB12CD34") == "S:  SerialNumber=<serial>"
    assert clean("x serial=AB12CD34 speed=480") == "x serial=<serial> speed=480"
    assert clean("70006040.serial: ttyTHS2 at MMIO") == "70006040.serial: ttyTHS2 at MMIO"
    assert clean("  api_key: abcdef") == "  api_key: <masked>"
    assert clean("joined MyNet now", ["mynet"]) == "joined <removed> now"
    print("self-test ok")


def main(argv):
    if argv == ["--self-test"]:
        return self_test()
    if len(argv) != 6 or argv[2] != "--date" or argv[4] != "--state":
        sys.exit(__doc__)
    raw, out, date, state = argv[0], argv[1], argv[3], argv[5]
    words_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".private-words")
    private_words = []
    if os.path.exists(words_file):
        with open(words_file, encoding="utf-8") as fh:
            private_words = sorted((w.strip().lower() for w in fh if w.strip()), key=len, reverse=True)
    else:
        print("note: no .private-words file; only the built-in patterns are masked")
    rules_file = os.path.join(os.path.dirname(words_file), ".private-lines")
    if os.path.exists(rules_file):
        with open(rules_file, encoding="utf-8") as fh:
            for rule in fh:
                if "\t" in rule and not rule.startswith("#"):
                    reading, pattern = rule.rstrip("\n").split("\t", 1)
                    DROP_LINES.setdefault(reading, []).append(re.compile(pattern))
    os.makedirs(out, exist_ok=True)
    written = 0
    for name, title in sorted(PUBLISH.items()):
        source = os.path.join(raw, name + (".json" if name == "ros-graph" else ".txt"))
        if not os.path.exists(source) or not os.path.getsize(source):
            print("not in this reading: %s" % name)
            continue
        with open(source, encoding="utf-8", errors="replace") as fh:
            text = fh.read().lstrip("\n")
        if name == "ros-graph":   # JSON cannot carry comment lines; the folder's README.md describes it
            target, head = os.path.join(out, name + ".json"), ""
            graph = clean_json(json.loads(text), private_words)
            for topic in graph.get("topics", []):   # a camera's calibration is one unit's own: keep its size, not its digits
                first = topic.get("first_message")
                if topic.get("name", "").endswith("camera_info") and isinstance(first, dict):
                    for key in ("d", "k", "r", "p"):
                        if isinstance(first.get(key), list):
                            first[key] = [round(x) if isinstance(x, float) else x for x in first[key]]
            body = json.dumps(graph, indent=1) + "\n"
        else:
            body = clean(text, private_words, name=name).rstrip("\n") + "\n"
            command = ""
            if body.startswith("$ "):
                command, body = body.split("\n", 1)
            head = "# %s\n# Read on %s. State of the robot: %s\n# Command: %s\n# Cleaned as CONTRIBUTING.md says.\n\n" % (
                title, date, state, command[2:] or "see tools/read-robot/")
            target = os.path.join(out, name + ".txt")
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(head + body)
        written += 1
    idle = sum(1 for rules in DROP_LINES.values() for rule in rules if rule not in USED)
    if idle:
        print("WARNING: %d rule(s) of .private-lines dropped nothing; a rule that stopped matching lets lines through" % idle)
    print("%d reading(s) written to %s; %d raw file(s) kept private" % (
        written, out, len([f for f in os.listdir(raw) if f.rsplit(".", 1)[0] not in PUBLISH])))


if __name__ == "__main__":
    main(sys.argv[1:])
