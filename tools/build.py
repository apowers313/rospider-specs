#!/usr/bin/env python3
"""Build and check the ROSpider spec.

    python3 tools/build.py              fill the generated blocks and write llms.txt
    python3 tools/build.py --check      change nothing; fail if anything is stale or breaks a rule
    python3 tools/build.py --self-test  check this script on a small made-up repository

Facts live in data/*.yaml. Pages show them through blocks such as

    <!-- BEGIN GENERATED table file=data/hardware/servos.yaml columns=servo_id,joint,origin,known_by -->
    <!-- END GENERATED -->

which this script fills in. Edit the data file or the text around a block, never the
lines between the two markers. Each marker stands alone on its line. The kinds of block:

    table file= columns= [where=field:value,...] [sort=field] [notes=no]
    entries file= columns= [where=] [lead=field] [code=field,...]   (a heading and a list for
        each record: 'lead' is its opening sentence, 'code' fields stand in code type)
    hazards [severity=] [page=] [id=] [form=short|evidence]      problems [kind=] [page=]
    traps      conflicts      words list=origin|known_by|find_by [form=may]
    unknowns [files=a,b|all] [where=] [how=] [todos=all] [count=yes]
    index form=short|table (all pages)      index part= [group=] (one folder; a hyphen for each
        space of the group's name)          a-to-z (named things)
    references (what this page cites)       reference-list (data/references.yaml)
    progress      paste-block

A page of the five parts starts with its page information, YAML inside an HTML comment, and
ends with a references block. Its TODO lines stand under "## Open questions" and nowhere else.

Needs PyYAML (pip install pyyaml).
"""
import datetime
import functools
import os
import re
import sys
import tempfile

try:
    import yaml
except ImportError:
    sys.exit("This script needs PyYAML. Run: pip install pyyaml  (Debian or Ubuntu: apt install python3-yaml)")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Where the published spec can be read.
SPEC_URL = "https://github.com/apowers313/rospider-specs"

# The closed word lists, and the only home of their meanings: word -> (shown as, meaning) and,
# for known_by, what a reader may do with the value. The words block prints them.
ORIGIN = {
    "off-the-shelf": ("off the shelf", "A catalog product or public software that exists apart from this robot and is used "
                      "unchanged. You can buy or download it separately. The Made by column says from whom; it can be the "
                      "maker itself (its bus servos are sold separately)."),
    "off-the-shelf-modified": ("off the shelf, modified", "Somebody else's product or software whose own content the maker "
                               "changed: patched source, a variant built for the maker. Settings alone do not count; the "
                               "entry says what was changed."),
    "maker-custom": ("custom (Hiwonder)", "Designed or written by the maker for this robot or its robot line, and not a "
                     "product of its own."),
    "owner-added": ("owner added", "Not part of the robot as sold. Added by an owner, including the tools and examples in "
                    "this repository."),
    "unknown": ("unknown", "Not established yet."),
}
KNOWN_BY = {
    "measured": ("measured", "Measured or queried on the examined robot: a meter, a caliper, a scale, the output of a "
                 "command, a recording.", "Use it."),
    "seen": ("seen", "Read by eye off the examined robot: a marking, label or printed board text that is legible in a named "
             "photograph.", "Use it."),
    "maker-code": ("Hiwonder's code", "Read from the maker's source code or configuration files, at a named version.",
                   "Use it. If it commands motion and was not also run on the robot, say so."),
    "maker-firmware": ("Hiwonder's firmware file", "Read out of the maker's published firmware file for the control "
                       "board by examining its bytes; the program was not run under a debugger. The examined board "
                       "probably runs another version (inferred).", "Use it for understanding. Confirm on the robot before relying on it."),
    "maker-schematic": ("Hiwonder's schematic", "Read from the maker's schematic. The board as built can differ from the "
                        "drawing.", "Use it for understanding. Confirm with a meter before wiring to it."),
    "maker-document": ("Hiwonder's document", "Stated in the maker's manual, product page, video, or a reply by its staff. "
                       "The maker's documents contradict the robot in places.",
                       "Use it, and say that it is the maker's statement."),
    "part-datasheet": ("part maker's document", "Stated by the maker of an off-the-shelf part about that part in general: in a "
                       "data sheet, a manual, public documentation or public source code.", "Use it for the part's limits, not for how this robot sets the part up."),
    "inferred": ("inferred", "Reasoned from other facts. The reasoning is written beside it.",
                 "Do not use it to set a position, a speed, a voltage or a register, or to wire anything, until it has "
                 "been checked."),
    "unknown": ("unknown", "Not known. How to find out is written beside it.", "Stop and ask; never guess."),
}
FIND_BY = {
    "teardown-photo": ("photograph it during the teardown", "A picture taken with the robot open settles it."),
    "teardown-measure": ("measure it during the teardown", "With the battery out: ruler, caliper, scale or meter."),
    "robot-on": ("read it from the robot while it is switched on", "Read or measured while the robot runs: a command, a "
                 "recording, a voltage or current."),
    "saved-files": ("write it up from the author's saved copies", "The author already has the answer in private copies (a "
                    "backup of the robot's storage, saved command output, the maker's code and schematic) and has not "
                    "written it up; other readers do not have these files. A table cell then says \"not written up yet\"."),
    "part-document": ("look it up in the part maker's documents", "A data sheet or manual of the part's manufacturer."),
    "ask-maker": ("ask Hiwonder", "Only the maker can say."),
    "not-findable": ("cannot be found without special equipment", "What was tried is noted."),
}
REFERENCES = "data/references.yaml"
REFERENCE_KINDS = {  # the order of overview/references.md
    "data-sheet": "Data sheets", "reference-manual": "Reference manuals", "design-guide": "Design guides",
    "application-note": "Application notes", "standard": "Standards", "software-documentation": "Software documentation",
    "maker-publication": "Hiwonder's publications", "product-page": "Product pages", "source-code": "Source code",
    "firmware": "Firmware files",
    "community": "Forums and community pages",
}
PARTS = ("overview", "hardware", "api", "software", "rebuild", "teardown")
STATUS = ("template", "draft", "checked")
PAGE_KEYS = ("title", "description", "part", "status", "order", "group")
COMMON = ("id", "origin", "known_by", "evidence", "find_by", "reason", "note",
          "conflict", "applies_to", "checked_on")
NOT_APPLICABLE = "n/a"  # written in any field that cannot apply to a record
TYPES = {"string": str, "integer": int, "number": (int, float), "boolean": bool, "list": list}
FIELD_KEYS = {"type", "meaning", "values", "required", "label", "must_be_known", "ref"}
FILE_KEYS = {"about", "index", "require", "plain_list", "complete", "open_ended", "fields", "records"}
LOCAL_EVIDENCE = ("evidence/", "images/", "upstream/", "examples/", "data/")
OTHER_EVIDENCE = ("source:", "robot:", "pending:")
BLOCK_ARGS = {
    "table": {"file", "columns", "where", "sort", "notes"},
    "entries": {"file", "columns", "where", "lead", "code"},
    "hazards": {"severity", "page", "id", "form"},
    "problems": {"kind", "page"},
    "unknowns": {"files", "where", "how", "todos", "count"},
    "index": {"part", "form", "group"},
    "words": {"list", "form"},
    "traps": set(), "conflicts": set(), "a-to-z": set(), "progress": set(), "references": set(),
    "reference-list": set(), "paste-block": set(),
}

MAX_PAGE_LINES = 500
MAX_COLUMNS = 7
MAX_SHORT = 80  # characters of a description before its " -- "
MAX_LISTED = 5  # more places or pages than this are folded
MAX_REFERENCES_OPEN = 10  # a longer list of cited documents at the foot of a page is folded
MAX_CELL = 300  # visible characters of a table cell; a longer one is pointed out, not refused
EMPTY = "_Not entered yet._\n"
INCOMPLETE = "- _This list is not complete yet; a missing row does not mean the robot lacks it._"
# Names that say nothing by themselves, like those made of digits: the A-to-Z list prints their kind first.
EVERYDAY = set("app attack clap close competition controller diagonally example init interfaces kick navigation open "
               "peripherals reset stepping twist wave yes".split())
SKIP_FOLDERS = ("__pycache__", "node_modules", "venv", "originals")
PICTURES = (".jpg", ".jpeg", ".png", ".webp", ".gif")
# Files that belong to someone else or are too large; they are linked, never stored here.
FORBIDDEN_TYPES = (".so", ".engine", ".pt", ".onnx", ".tflite", ".task", ".hex", ".bin", ".img",
                   ".pdf", ".zip", ".gz", ".rar", ".apk")
# Addresses that may appear: placeholders, standard addresses, and the hotspot network that
# the maker's own manual prints. Anything else is treated as the owner's and refused.
ALLOWED_ADDRESS = re.compile(r"^(0\.0\.0\.0|127\.0\.0\.1|255\.255\.\d+\.\d+|239\.255\.0\.1|172\.17\.0\.1"
                             r"|192\.168\.149\.\d+)$")
PRIVATE_PATTERNS = (
    ("network hardware address", re.compile(r"\b[0-9A-Fa-f]{2}(?:[:-][0-9A-Fa-f]{2}){5}\b")),
    ("link-local network address", re.compile(r"(?i)\bfe80:")),
    ("private key", re.compile(r"BEGIN [A-Z ]*PRIVATE KEY")),
    ("public key", re.compile(r"(?:ssh-(?:rsa|dss|ed25519)|ecdsa-sha2-\S+) " + "AAAA")),
    ("password hash", re.compile(r"\$(?:[156]|2[abxy]|y|gy|7)\$[^\s$]+\$")),
    ("password in a setting", re.compile(r"(?i)\b(?:psk|passphrase|password|passwd)\b[\"']?[ \t]*[=:][ \t]*"
                                         r"[\"']?[^\s\"'<{`]{6,}")),
)
ADDRESS = re.compile(r"(?<![\d.])\d{1,3}(?:\.\d{1,3}){3}(?![\d.])")
# In a capture (evidence/), package lists are full of version numbers with four parts. There a
# dotted number counts as an address only if it lies in a range that home and office networks
# use and is not glued to the rest of a version string (an epoch before it, a suffix after it).
HOME_RANGE = re.compile(r"^(10\.|192\.168\.|169\.254\.|172\.(1[6-9]|2\d|3[01])\.|100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.)")
VERSION_BEFORE = re.compile(r"(?:[A-Za-z0-9+~_-]|\d:)$")
VERSION_AFTER = re.compile(r"[A-Za-z0-9+~_-]")

BLOCK = re.compile(r"^(<!-- BEGIN GENERATED (\S[^\n]*?) -->\n)((?:(?!<!-- (?:BEGIN|END) GENERATED).*\n)*)"
                   r"(<!-- END GENERATED -->)$", re.M)
MARKER = re.compile(r"^[ \t]*<!-- (?:BEGIN|END) GENERATED", re.M)
FENCE = re.compile(r"^[ \t]*(```+|~~~+).*?(?:^[ \t]*\1[`~]*[ \t]*$|\Z)", re.S | re.M)  # one left open runs to the end
CODE = re.compile(r"`[^`\n]*`")
TODO = re.compile(r"TODO\(([a-z-]+)\):[ \t]*(.+(?:\n(?![ \t]*(?:[-*+][ \t]|\d+\.[ \t]|#+[ \t]|[|<>]|TODO\(|```|$)).+)*)")
BAD_TODO = re.compile(r"\bTODO(?:[ \t]*:|[ \t]+\(|\((?![a-z-]+\):))")
LINK = re.compile(r"\]\(<?([^)\s>]+)[^)]*\)")
# A link to a reference and the places that follow it: 'section 5.3, page 4', '(sheet A2)', 'pages 3, 4
# and 7', 'section "Power input"'. The text may wrap anywhere between two words.
GAP = r"(?:[ \t]+|[ \t]*\n[ \t]*(?:>[ \t]*)?)"
NUMBER = r'(?:"[^"]+"|[A-Z]{0,2}-?\d+[a-z]?(?:[.-][A-Z]?\d+[a-z]?)*\b|[A-Z]\b(?![\'-]))'
PLACE = "(?:appendix|chapter|figure|line|page|section|sheet|table|topic)"
CITE = re.compile(r"\]\(<?(?:[^)\s>]*/)?references\.md#([a-z0-9-]+)[^)]*\)"
                  r"((?:[,;]?GAP\(?(?:and GAP)?(?i:PLACE)(?:es|s)GAP NUMBER(?:(?:,GAP(?:(?:and|to)GAP)?|GAP(?:and|to)GAP)NUMBER)*\)?"
                  r"|[,;]?GAP\(?(?:and GAP)?(?i:PLACE)GAP NUMBER\)?)*)"
                  .replace("GAP ", "GAP").replace("and GAP", "andGAP").replace("GAP", GAP)
                  .replace("NUMBER", NUMBER).replace("PLACE", PLACE))
INDIRECT = re.compile(r"^[ \t]*\[(?!\^)[^\]\n]+\]:[ \t]*\S+|<a\s[^>]*href", re.M)
URL = re.compile(r"https?://[^\s)>\]\"'|]+")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
# The path of a page, data file or script of this repository, in text or code type. A path on the
# robot is written from its root, so it starts with a slash and does not match.
OWN_PATH = re.compile(r"(?<![\w./:<>*-])(?:%s|data|tools|tests|images|evidence|upstream|examples)/[\w./-]*\.(?:md|yaml|py|sh)\b"
                      % "|".join(PARTS))


# ---------------------------------------------------------------- reading

class UniqueLoader(yaml.SafeLoader):
    """YAML that refuses a key written twice (plain YAML silently keeps the last one)."""

    def construct_mapping(self, node, deep=False):
        keys = [k.value for k, _ in node.value if isinstance(k.value, str)]
        twice = sorted({k for k in keys if keys.count(k) > 1})
        if twice:
            raise yaml.constructor.ConstructorError(
                None, None, "key written twice: " + ", ".join(twice), node.start_mark)
        return super().construct_mapping(node, deep)


def load(text):
    return yaml.load(text, UniqueLoader)  # a safe loader: no code is run


def read(path):
    try:
        with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
            return fh.read()
    except UnicodeDecodeError:
        sys.exit("%s: not UTF-8 text" % path)


def walk():
    """Every file of the repository, as a path relative to its root, with forward slashes."""
    out = []
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d == ".github" or not d.startswith(".") and d not in SKIP_FOLDERS)
        for name in sorted(files):
            if name == ".private-words":
                continue
            out.append(os.path.relpath(os.path.join(folder, name), ROOT).replace(os.sep, "/"))
    return out


def page_info(text, path="a page"):
    """(fields, body) of a page that starts with its page information in an HTML comment (GitHub
    would print YAML front matter as a table above the title); ({}, text) otherwise."""
    end = text.find("\n-->\n")
    if not text.startswith("<!--\n") or end < 0:
        return {}, text
    if "-->" in text[:end]:
        sys.exit("%s: the page information must not hold '-->'; it would end the comment" % path)
    meta = load(text[5:end + 1]) or {}
    if not isinstance(meta, dict):
        sys.exit("%s: the page information must be lines of 'name: value'" % path)
    return meta, text[end + 5:]


def prose(text):
    """A page without its code fences, so that examples are not read as content."""
    return FENCE.sub("", text)


def blank(text, *patterns):
    """The text with every match turned into spaces, so that positions stay the same."""
    for pattern in patterns:
        text = pattern.sub(lambda m: re.sub(r"[^\n]", " ", m.group()), text)
    return text


def slug(title):
    """The anchor name GitHub makes from the text of a heading."""
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


@functools.lru_cache(maxsize=None)  # asked for tens of thousands of times, for some 200 texts
def headings(text):
    """(position, level, title, anchor name as GitHub makes it) of every heading of a page."""
    out, seen = [], {}
    for match in re.finditer(r"^(#{1,6})[ \t]+(.+?)[ \t]*$", blank(text, FENCE), flags=re.M):
        title = re.sub(r"[ \t]+#+$", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", match.group(2)))
        name = slug(title)
        count = seen.get(name, 0)
        seen[name] = count + 1
        out.append((match.start(), len(match.group(1)), title, name if not count else "%s-%d" % (name, count)))
    return out


def section(text, position):
    """'#anchor' of the heading above a position; '' under the page's title."""
    above = [h for h in headings(text) if h[0] < position]
    return "#" + above[-1][3] if above and above[-1][1] > 1 else ""


def blocks(text):
    """(match, kind, arguments) of every generated block that is written correctly."""
    for match in BLOCK.finditer(text):
        words = match.group(2).split()
        if all("=" in w for w in words[1:]):
            yield match, words[0], dict(w.split("=", 1) for w in words[1:])


def todos(text):
    """(how to find out, what) for every TODO in a page; one that wraps is joined."""
    out = []
    body = prose(BLOCK.sub("", text))
    for match in TODO.finditer(body):
        how, what = match.group(1), " ".join(part.strip() for part in match.group(2).split("\n"))
        line_start = body.rfind("\n", 0, match.start()) + 1
        if body[line_start:match.start()].lstrip().startswith("|"):  # inside a table cell
            what = what.split(" | ")[0].rstrip(" |")
        out.append((how, re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", what)))
    return out


def is_date(value):
    try:
        return bool(DATE.fullmatch(str(value)) and datetime.date.fromisoformat(str(value)))
    except ValueError:
        return False


def is_unknown(value):
    return isinstance(value, dict) and "unknown" in value


def is_qualified(value):
    return isinstance(value, dict) and "value" in value


def bare(value):
    """A value without the known_by and evidence of its own."""
    return value["value"] if is_qualified(value) else value


def one_of(value, words):
    return isinstance(value, str) and value in words


def as_list(value):
    return value if isinstance(value, list) else [value] if value else []


def records_of(data):
    records = data.get("records") if isinstance(data, dict) else None
    return [r for r in records if isinstance(r, dict)] if isinstance(records, list) else []


# ---------------------------------------------------------------- checking data

def check_pointer(pointer, sources, where):
    """Errors for one evidence pointer."""
    if not isinstance(pointer, str) or not pointer.strip():
        return ["%s: an evidence pointer must be text" % where]
    for prefix in LOCAL_EVIDENCE + OTHER_EVIDENCE:
        if pointer.startswith(prefix) and not pointer[len(prefix):].strip():
            return ["%s: evidence pointer '%s' names nothing" % (where, pointer)]
    if pointer.startswith(LOCAL_EVIDENCE):
        path = pointer.split("#")[0].split(" ")[0]
        if not os.path.isfile(os.path.join(ROOT, path)):
            return ["%s: evidence file %s does not exist" % (where, path)]
        return []
    if pointer.startswith("source:"):
        ident = pointer[7:].split(" ")[0]
        if sources is not None and ident not in sources:
            return ["%s: source '%s' is not listed in data/references.yaml" % (where, ident)]
        return []
    if pointer.startswith(OTHER_EVIDENCE):
        return []
    return ["%s: evidence pointer '%s' must start with one of %s"
            % (where, pointer, ", ".join(LOCAL_EVIDENCE + OTHER_EVIDENCE))]


def check_basis(holder, where, sources):
    """Errors in the known_by / evidence / find_by / reason of a record or a qualified value."""
    bad = []
    known = holder.get("known_by")
    if not one_of(known, KNOWN_BY):
        return ["%s: known_by is '%s'; allowed: %s" % (where, known, ", ".join(KNOWN_BY))]
    if known == "unknown":
        if not one_of(holder.get("find_by"), FIND_BY):
            bad.append("%s: known_by unknown needs find_by, one of: %s" % (where, ", ".join(FIND_BY)))
    else:
        pointers = as_list(holder.get("evidence"))
        if not pointers:
            bad.append("%s: needs evidence (known_by is %s)" % (where, known))
        for pointer in pointers:
            bad += check_pointer(pointer, sources, where)
        if known == "part-datasheet" and not any(re.match(r"source:\S+ +\S", str(p)) for p in pointers):
            bad.append("%s: known_by part-datasheet needs evidence 'source:<id> <place>', with the section, "
                       "table or page" % where)
    if known == "inferred" and not holder.get("reason"):
        bad.append("%s: known_by inferred needs a reason" % where)
    return bad


def check_remarks(holder, where):
    """Errors in the remarks that stand beside a record or a single value."""
    return ["%s: %s must be text" % (where, key) if not isinstance(holder[key], str) else
            "%s: %s must not link to a reference; name it in evidence or in the references field" % (where, key)
            for key in ("note", "reason", "conflict", "applies_to")
            if key in holder and (not isinstance(holder[key], str) or "references.md" in holder[key])]


def check_data(path, data, sources=None):
    """Errors in one data file (already parsed)."""
    bad = []
    if not isinstance(data, dict) or set(data) - FILE_KEYS:
        return ["%s: top level must hold only %s" % (path, ", ".join(sorted(FILE_KEYS)))]
    fields = data.get("fields") or {}
    if not isinstance(fields, dict) or not isinstance(data.get("records") or [], list):
        return ["%s: 'fields' must be a mapping and 'records' a list" % path]
    if not isinstance(data.get("about"), str):
        bad.append("%s: 'about' must say in a sentence what one record is" % path)
    if "index" in data and data["index"] not in fields:
        bad.append("%s: 'index' must name the field a reader looks a record up by" % path)
    for name, spec in fields.items():
        where = "%s: field %s" % (path, name)
        if not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", name):
            bad.append("%s: use lowercase words joined by underscores (in quotes if YAML reads the word "
                       "as yes or no)" % where)
            continue
        if name in COMMON:
            bad.append("%s is a common field and must not be declared again" % where)
        if not isinstance(spec, dict) or set(spec) - FIELD_KEYS:
            bad.append("%s: allowed keys are %s (put the meaning in double quotes: a comma ends an "
                       "unquoted one)" % (where, ", ".join(sorted(FIELD_KEYS))))
            continue
        if spec.get("type") not in TYPES:
            bad.append("%s: type must be one of %s" % (where, ", ".join(TYPES)))
        if not spec.get("meaning"):
            bad.append("%s: needs a meaning" % where)
        kind = TYPES.get(spec.get("type"))
        kind = str if kind is list else kind  # the allowed values of a list field are those of one element
        for allowed in spec.get("values") or []:
            if kind and (not isinstance(allowed, kind) or (kind is not bool and isinstance(allowed, bool))):
                bad.append("%s: allowed value %r is not a %s (YAML reads a bare yes, no, on or off as "
                           "true or false: put it in quotes)" % (where, allowed, spec["type"]))
    require = data.get("require") or []
    seen = set()
    for number, record in enumerate(data.get("records") or [], 1):
        if not isinstance(record, dict):
            bad.append("%s: record %d is not a mapping" % (path, number))
            continue
        ident = record.get("id")
        where = "%s: %s" % (path, ident if isinstance(ident, str) else "record %d" % number)
        if not isinstance(ident, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", ident):
            bad.append("%s: id must be lowercase letters, digits and hyphens" % where)
        elif ident in seen:
            bad.append("%s: id used twice" % where)
        else:
            seen.add(ident)
        for key in record:
            if key not in fields and key not in COMMON:
                bad.append("%s: '%s' is not a field of this file" % (where, key))
        for key in list(require) + [n for n, s in fields.items() if isinstance(s, dict) and s.get("required")]:
            if key not in record:
                bad.append("%s: '%s' is required" % (where, key))
        if "origin" in record and not one_of(record["origin"], ORIGIN):
            bad.append("%s: origin is '%s'; allowed: %s" % (where, record["origin"], ", ".join(ORIGIN)))
        if "checked_on" in record and not is_date(record["checked_on"]):
            bad.append("%s: checked_on must be a date such as 2026-12-28" % where)
        bad += check_remarks(record, where)
        if not data.get("plain_list"):  # a plain list holds no facts about the robot
            bad += check_basis(record, where, sources)
        for key, value in record.items():
            spec = fields.get(key)
            if not isinstance(spec, dict):
                continue
            spot = "%s.%s" % (where, key)
            if spec.get("must_be_known") and (value == NOT_APPLICABLE or isinstance(value, dict)):
                bad.append("%s: must be a plain, known value here" % spot)
                continue
            if value == NOT_APPLICABLE:
                continue
            if isinstance(value, dict):
                bad += check_remarks(value, spot)
            if is_unknown(value):
                if not one_of(value["unknown"], FIND_BY) or set(value) - {"unknown", "note"} \
                        or not isinstance(value.get("note", ""), str):
                    bad.append("%s: write {unknown: <how to find out>, note: \"...\"}; how to find out is one of %s"
                               % (spot, ", ".join(FIND_BY)))
                continue
            if is_qualified(value):
                if set(value) - {"value", "known_by", "evidence", "reason", "note"}:
                    bad.append("%s: a value with its own basis holds value, known_by, evidence, reason, note" % spot)
                bad += check_basis(value, spot, sources)
                value = value["value"]
            if key == "datasheet_place" and not re.match(r"source:\S+ +\S", str(value)):
                bad.append("%s: write the pointer 'source:<id> <place>'" % spot)
            elif isinstance(value, str) and value.startswith("source:"):
                bad += check_pointer(value, sources, spot)
            if value == "unknown":
                bad.append("%s: never a bare 'unknown'; write {unknown: <how to find out>}" % spot)
            kind = TYPES.get(spec.get("type"))
            if kind and (not isinstance(value, kind) or (kind is not bool and isinstance(value, bool))):
                bad.append("%s: should be %s" % (spot, spec["type"]))
                continue
            allowed = spec.get("values")
            for item in value if isinstance(value, list) else [value]:
                if isinstance(value, list) and (isinstance(item, bool) or not isinstance(item, (str, int, float))):
                    bad.append("%s: every entry of a list is text or a number (put an entry that holds "
                               "a colon in double quotes)" % spot)
                elif allowed and item not in allowed:
                    bad.append("%s: '%s' is not one of %s" % (spot, item, ", ".join(map(str, allowed))))
    return bad


def check_refs(datasets, files):
    """Errors in values that name a page or a record of another file (field key 'ref').

    'ref: page' must name a page that exists. 'ref: <file>#<field>' must name a value that some
    record of that file holds; it is enforced once that file is marked complete, and always for
    hazards and references, so that a half-filled spec can still be built.
    """
    bad = []
    for path, data in datasets.items():
        for name, spec in (data.get("fields") or {}).items():
            ref = spec.get("ref") if isinstance(spec, dict) else None
            if not ref:
                continue
            target, _, column = str(ref).partition("#")
            if ref != "page" and (target not in datasets or not column):
                bad.append("%s: field %s: ref must be 'page' or '<data file>#<field>'" % (path, name))
                continue
            strict = ref == "page" or target in ("data/hazards.yaml", REFERENCES) or datasets[target].get("complete")
            known = set() if ref == "page" else {
                plain(bare(r.get(column)))
                for r in records_of(datasets[target])}
            for record in records_of(data):
                value = bare(record.get(name))
                if value is None or value == NOT_APPLICABLE or isinstance(value, dict):
                    continue
                for item in value if isinstance(value, list) else [value]:
                    where = "%s: %s.%s" % (path, record.get("id"), name)
                    if ref == "page":
                        if item not in files or not str(item).endswith(".md"):
                            bad.append("%s: '%s' is not a page of this spec" % (where, item))
                    elif strict and plain(item) not in known:
                        bad.append("%s: '%s' is not a %s in %s" % (where, item, column, target))
    return bad


def check_references(datasets):
    """Errors in data/references.yaml that its field definitions cannot express."""
    bad, urls = [], {}
    for r in records_of(datasets.get(REFERENCES, {})):
        where = "%s: %s" % (REFERENCES, r.get("id"))
        first = urls.setdefault(str(r.get("url")).rstrip("/"), r.get("id"))
        if first != r.get("id"):
            bad.append("%s: has the same url as '%s'; keep one entry per document" % (where, first))
        if not is_date(r.get("date_read")):
            bad.append("%s: date_read must be the day somebody opened the link, such as 2026-12-28" % where)
        bad += ["%s: %s must start with http:// or https://" % (where, key) for key in ("url", "archive")
                if (key in r or key == "url") and not URL.fullmatch(str(r.get(key)))]
        if r.get("kind") not in REFERENCE_KINDS:
            bad.append("%s: kind must be one of %s" % (where, ", ".join(REFERENCE_KINDS)))
        if r.get("how_used") in ("copied", "short-quote") and not r.get("terms"):
            bad.append("%s: what is copied or quoted needs its terms" % where)
    return bad


# ---------------------------------------------------------------- rendering

def flat(text):
    """Text from a data file made safe for one line of Markdown: no line breaks, no stray HTML."""
    text = " ".join(str(text).split())
    return re.sub(r"(`[^`]*`)|<(?=[A-Za-z/!])", lambda m: m.group(1) or "&lt;", text)


def cell(text):
    return flat(text).replace("|", "\\|")


def plain(value):
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, list):
        return "; ".join(plain(v) for v in value)
    return str(value)


def link(target, page):
    return os.path.relpath(os.path.join(ROOT, target),
                           os.path.dirname(os.path.join(ROOT, page))).replace(os.sep, "/")


def ref_name(ref):
    return flat(ref.get("short") or ref["title"])


def show_pointer(pointer, page):
    if pointer.startswith(LOCAL_EVIDENCE):
        path = pointer.split("#")[0].split(" ")[0]
        return "[%s](%s)%s" % (path, link(path, page), pointer[len(path):])
    if pointer.startswith("source:"):
        ident, _, rest = pointer[7:].partition(" ")
        return "[%s](%s#%s)%s" % (ident, link("overview/references.md", page), ident, " " + rest if rest else "")
    return pointer


def show(record, name, page, refs=None):
    """The text of one table cell. A value never loses the word that says how it is known.
    'refs' are the records of data/references.yaml by id, for a references column."""
    if name == "origin":
        return ORIGIN.get(record.get("origin"), ("not recorded",))[0]
    if name == "known_by":
        return KNOWN_BY.get(record.get("known_by"), ("not recorded",))[0]
    if name == "evidence":
        return "; ".join(show_pointer(p, page) for p in as_list(record.get("evidence"))) or "none"
    if name not in record:
        return "not recorded"
    value = record[name]
    if value == NOT_APPLICABLE:
        return "does not apply"
    if name == "page" and isinstance(value, str) and value.endswith(".md"):
        return "[%s](%s)" % (value, link(value, page))
    if is_unknown(value):
        if value["unknown"] == "saved-files":
            return "not written up yet"
        return "unknown (%s)" % FIND_BY[value["unknown"]][0]
    if name == "references" and refs:
        return "; ".join("[%s](%s) ([entry](%s#%s))" % (
            ref_name(refs[i]), refs[i]["url"], link("overview/references.md", page), i) for i in as_list(bare(value)))
    if isinstance(value, str) and value.startswith("source:"):
        return show_pointer(value, page)
    if is_qualified(value):
        return "%s (%s)" % (plain(value["value"]), KNOWN_BY.get(value.get("known_by"), "?")[0])
    return plain(value)


def heading(name, fields):
    if name == "known_by":
        return "Known by"
    spec = fields.get(name) or {}
    return spec.get("label") or name.replace("_", " ").capitalize()


def matches(record, where):
    """True if the record passes every field:value filter. An unknown value passes, so that a
    list such as 'can move the robot' errs toward showing a record."""
    for part in filter(None, (where or "").split(",")):
        key, _, wanted = part.partition(":")
        value = record.get(key)
        if is_unknown(value):
            continue
        if is_qualified(value):
            value = value["value"]
        if plain(value) != wanted and not (isinstance(value, list) and wanted in [plain(v) for v in value]):
            return False
    return True


def table(args, page, datasets):
    data = datasets[args["file"]]
    fields = data.get("fields") or {}
    columns = args["columns"].split(",")
    records = [r for r in records_of(data) if matches(r, args.get("where"))]
    if args.get("sort"):
        def key(record):
            value = bare(record.get(args["sort"]))
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                return (0, value, [])
            if value is None or isinstance(value, dict):
                return (2, 0, [])
            return (1, 0, [(0, int(t), "") if t.isdigit() else (1, 0, t) for t in re.split(r"(\d+)", plain(value))])
        records.sort(key=key)
    if not records:
        return "_None._\n" if data.get("complete") else EMPTY
    refs = {r["id"]: r for r in records_of(datasets.get(REFERENCES, {}))}
    lines = ["| " + " | ".join(heading(c, fields) for c in columns) + " |",
             "|" + "---|" * len(columns)]
    for record in records:
        lines.append("| " + " | ".join(cell(show(record, c, page, refs)) for c in columns) + " |")
    if args.get("notes") != "no":
        remarks, notes = {}, []  # remarks: text -> the records that carry it, so that it is printed once
        for record in records:
            parts = [flat(record[k]) if k == "note" else "%s: %s" % (label, flat(record[k]))
                     for k, label in (("note", ""), ("reason", "Reasoning"), ("conflict", "Another source says"),
                                      ("applies_to", "Applies to")) if record.get(k)]
            if parts:
                remarks.setdefault(" ".join(parts), {})[cell(show(record, columns[0], page))] = True
        notes += ["- **%s:** %s" % (("; " if any("," in name for name in names) else ", ").join(names), text)
                  for text, names in remarks.items()]
        chosen = [part.partition(":")[0] for part in args.get("where", "").split(",")]
        if not data.get("complete") and not data.get("open_ended") and not {"id", "name", data.get("index")} & set(chosen):
            notes.append(INCOMPLETE)  # fill() keeps it once for each data file and page
        if notes:
            lines += [""] + notes
    return "\n".join(lines) + "\n"


def entries(args, page, datasets, pages):
    """One entry for each record: a heading with its name in code type, the 'lead' field as a
    sentence, then a line for each column that applies. A list becomes a line for each item, with
    the term before ' -- ' in code type; a hazard becomes a link to its full text."""
    data = datasets[args["file"]]
    fields, code = data.get("fields") or {}, args.get("code", "").split(",")
    known = {h["id"]: h for h in records_of(datasets.get("data/hazards.yaml", {}))}
    out = []
    for record in [r for r in records_of(data) if matches(r, args.get("where"))]:
        out += ["#### `%s`" % record["name"], ""]
        if record.get(args.get("lead")):
            out += [flat(show(record, args["lead"], page)), ""]
        for name in args["columns"].split(","):
            value, label = bare(record.get(name)), heading(name, fields)
            if record.get(name, NOT_APPLICABLE) == NOT_APPLICABLE and name not in ("origin", "known_by"):
                continue
            if name == "hazards" and isinstance(value, list) and all(v in known for v in value):
                out.append("- **%s:** %s" % (label, "; ".join(
                    "[%s](%s)" % (flat(known[v]["title"]), full_text(known[v], page, pages)) for v in value)))
            elif isinstance(value, list) and name != "evidence":
                out.append("- **%s:**" % label)
                for term, sep, rest in (plain(v).partition(" -- ") for v in value):
                    out.append("  - `%s`%s" % (term, " -- " + flat(rest) if sep else ""))
            elif name in code:
                out.append("- **%s:** `%s`" % (label, plain(value).strip("`")))
            else:
                out.append("- **%s:** %s" % (label, flat(show(record, name, page))))
        remarks = [flat(record[k]) if k == "note" else "%s: %s" % (label, flat(record[k]))
                   for k, label in (("note", ""), ("reason", "Reasoning"), ("conflict", "Another source says"),
                                    ("applies_to", "Applies to")) if record.get(k)]
        out += ["", " ".join(remarks), ""] if remarks else [""]
    return "\n".join(out).rstrip("\n") + "\n" if out else EMPTY


def hazard_line(h):
    text = "HAZARD: **%s.** %s %s %s" % (h["title"], h["do_not"], h["because"], h["instead"])
    if h.get("recover"):
        text += " To recover: %s" % h["recover"]
    if h.get("note"):
        text += " %s" % h["note"]
    return flat(text + " (Known by: %s.)" % KNOWN_BY.get(h.get("known_by"), "?")[0])


def hazards_shown(args, datasets):
    return [h for h in records_of(datasets.get("data/hazards.yaml", {}))
            if all(h.get(key) == args[key] for key in ("severity", "page", "id") if key in args)]


def full_text(hazard, page, pages):
    """Where the full text of a hazard stands: on the page it names, else on the hazards page."""
    for path in (hazard.get("page"), "overview/hazards.md"):
        for match, kind, args in blocks(pages[path][1]) if path in pages else ():
            if kind == "hazards" and "form" not in args and hazard in hazards_shown(args, {"data/hazards.yaml": {"records": [hazard]}}):
                anchor = section(pages[path][1], match.start())
                return anchor if anchor and path == page else link(path, page) + anchor
    return link("overview/hazards.md", page)


def hazards(args, page, datasets, pages):
    """Hazards in full, or form=short (one line each, with a link to the full text), or
    form=evidence (what each rests on)."""
    rows = hazards_shown(args, datasets)
    if args.get("form") == "short":
        out = ["- HAZARD: %s ([full text](%s))\n" % (flat(h.get("short") or h["do_not"]), full_text(h, page, pages))
               for h in rows]
    elif args.get("form") == "evidence":
        out = ["- **%s:** %s\n" % (flat(h["title"]), flat(show(h, "evidence", page))) for h in rows]
    else:
        out = ["- %s\n" % hazard_line(h) for h in rows]
    return "".join(out) or "_No hazards recorded yet._\n"


def problems_shown(args, datasets):
    return [p for p in records_of(datasets.get("data/problems.yaml", {}))
            if all(p.get(key) == args[key] for key in ("kind", "page") if key in args)]


def problems(args, page, datasets):
    """Known problems of one kind or one page, each as a short headed section."""
    out = []
    for p in problems_shown(args, datasets):
        out += ["### %s" % flat(p["title"]), ""]
        for label, key in (("Affects", "affects"), ("What you see", "symptom"), ("Why", "cause"),
                           ("What to do", "workaround"), ("Reported to Hiwonder", "upstream_report")):
            if key in p:
                out.append("- **%s:** %s" % (label, flat(show(p, key, page))))
        out += ["- **Known by:** %s" % show(p, "known_by", page),
                "- **Evidence:** %s" % flat(show(p, "evidence", page)), ""]
    return "\n".join(out) if out else "_None recorded yet._\n"


def traps(args, page, datasets):
    rows = rows_shown("traps", args, datasets)
    return "".join("- %s\n" % flat("**%s.** %s Do this: %s" % (p["title"], p["symptom"], p["workaround"]))
                   for p in rows) or "_None recorded yet._\n"


def conflicts(args, page, datasets):
    """Every statement of another source that lost against the value recorded."""
    out = ["- `%s` %s: %s\n" % (path, r.get("id"), flat(r["conflict"]))
           for path, data in sorted(datasets.items()) for r in records_of(data) if r.get("conflict")]
    return "".join(out) or "_None recorded yet._\n"


def words(args, page):
    """The table of the origin, known_by or find_by words, from the lists at the top of this script."""
    if args["list"] != "known_by":
        rows = [["Word in data files", "Shown as", "Meaning"]]
        rows += [["`%s`" % w, *t] for w, t in (ORIGIN if args["list"] == "origin" else FIND_BY).items()]
    elif args.get("form") == "may":
        rows = [["known_by", "What you may do with the value"]] + [["`%s`" % w, t[2]] for w, t in KNOWN_BY.items()]
    else:
        rows = [["Word in data files", "Shown as", "Meaning", "What you may do with the value"]]
        rows += [["`%s`" % w, *t] for w, t in KNOWN_BY.items()]
    rows.insert(1, ["---"] * len(rows[0]))
    return "".join("| %s |\n" % " | ".join(row) for row in rows)


# ---- what the blocks of a page show

def block_file(kind, args):
    """The data file whose records a block shows; None if it shows none of one file."""
    return {"table": args.get("file"), "entries": args.get("file"),
            "hazards": "data/hazards.yaml", "problems": "data/problems.yaml",
            "traps": "data/problems.yaml", "reference-list": REFERENCES}.get(kind)


def rows_shown(kind, args, datasets):
    """The records that a block shows."""
    if kind == "hazards":
        return hazards_shown(args, datasets)
    if kind == "problems":
        return problems_shown(args, datasets)
    rows = records_of(datasets.get(block_file(kind, args), {}))
    if kind == "traps":
        return [r for r in rows if r.get("agent_trap") is True]
    return [r for r in rows if matches(r, args.get("where"))]


def shown_where(datasets, pages):
    """(data file, record id) -> the (page, '#section') places whose tables show the record; the
    page that shows most of the file's records comes first, after the record's own entry if an
    entries block shows it."""
    spots, count, own = {}, {}, {}
    for path, (meta, body) in sorted(pages.items()):
        for match, kind, args in blocks(body) if meta else ():
            if kind == "table":
                for record in rows_shown(kind, args, datasets):
                    spots.setdefault((args["file"], record.get("id")), []).append((path, section(body, match.start())))
                    count.setdefault((args["file"], path), []).append(record.get("id"))
            if kind == "entries":
                for record in rows_shown(kind, args, datasets):
                    own[args["file"], record.get("id")] = (path, "#" + slug("`%s`" % record.get("name")))
    for (name, _), places in spots.items():
        places.sort(key=lambda place: (-len(set(count[name, place[0]])), -len(count[name, place[0]])))
    for key, place in own.items():
        spots[key] = [place] + spots.get(key, [])
    return spots


def page_title(pages, path):
    return flat(pages[path][0].get("title", path))


def home(name, record, page, pages, spots):
    """A link to where a record is shown, by preference on the page the record names: at the heading that
    holds its name in code type, at the table of its fields, at the section to which that page itself links
    the name, else at the table that shows it. '' if it is shown nowhere."""
    places, own, called = spots.get((name, record.get("id")), []), record.get("page"), str(record.get("name"))
    named = []
    if own in pages:
        body = pages[own][1]
        named = [(own, "#" + h[3]) for h in headings(body) if "`%s`" % called in h[2]]
        named += [(own, section(body, match.start())) for match, kind, args in blocks(body)
                  if kind == "table" and "interface:" + called in args.get("where", "").split(",")]
        named += [(own, anchor) for anchor in re.findall(r"\[`%s`\]\((#[^)]+)\)" % re.escape(called), body)]
    places = named + [p for p in places if p[0] == own] + places
    if not places:
        return ""
    path, anchor = places[0]
    if anchor.startswith("#off-the-shelf"):  # the page as a whole is about the part
        anchor = ""
    return "[%s](%s%s)" % (page_title(pages, path), link(path, page), anchor)


# ---- indexes

def part_name(part):
    return "API" if part == "api" else part.capitalize()


def part_pages(pages, part):
    """(group, title, path, meta) of every page of a part, in reading order: by 'order', then by
    title; pages without a group first, then each group by its lowest 'order'."""
    rows = [(str(meta.get("group", "")), meta.get("order", 999), page_title(pages, path), path)
            for path, (meta, _) in pages.items() if meta.get("part") == part]
    first = {}
    for group, order, _, _ in rows:
        first[group] = min(order, first.get(group, order))
    return [(group, title, path, pages[path][0])
            for group, _, title, path in sorted(rows, key=lambda r: (r[0] != "", first[r[0]], r))]


def short_clause(meta):
    return flat(meta.get("description", "")).split(" -- ")[0]


def chapter_sentence(pages, part):
    """The first sentence of a folder's README, without its links; '' if a block or a list stands there."""
    match = re.match(r"\s*# .*\n\s*(?![<#|`\[-])((?:.+\n)+)", pages.get(part + "/README.md", ({}, ""))[1])
    text = " ".join(re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", match.group(1)).split()) if match else ""
    return re.split(r"(?<=\.)\s", text)[0]


def index(args, page, datasets, pages):
    """All pages in short, all pages as a table for agents, or the pages of one part in full."""
    if args.get("form") == "table":
        return index_table(datasets, pages)
    out = []
    for part in [args["part"]] if "part" in args else PARTS:
        if "part" not in args:
            about = chapter_sentence(pages, part)
            out += ["", "**[%s](%s)**" % (part_name(part), link(part + "/README.md", page)) + (" -- " + about if about else ""), ""]
        last = ""
        for group, title, path, meta in part_pages(pages, part):
            if "group" in args and group.replace(" ", "-") != args["group"]:
                continue
            if group != last and "group" not in args:
                out += [""] * (out[-1:] != [""]) + [("## %s" if "part" in args else "_%s_") % group, ""]
            last = group
            out.append("- [%s](%s) -- %s%s" % (
                title, link(path, page), flat(meta.get("description", "")) if "part" in args else short_clause(meta),
                " _(outline)_" if meta.get("status") == "template" else ""))
    return "\n".join(out).strip("\n") + "\n" if out else "_No pages yet._\n"


def index_table(datasets, pages):
    out = ["| Page | What it covers | Data | State |", "|---|---|---|---|"]
    for part in PARTS:
        for _, _, path, meta in part_pages(pages, part):
            shown = [(block_file(kind, args), kind, args) for _, kind, args in blocks(pages[path][1])]
            names = list(dict.fromkeys(name for name, _, _ in shown if name))
            names.sort(key=lambda n: n in ("data/components.yaml", "data/hazards.yaml"))  # on nearly every page: last
            # what lists open points, names or lost statements reads every data file; name those it found
            names += sorted(f for f, data in datasets.items() if f not in names and any(
                kind == "conflicts" and any(r.get("conflict") for r in records_of(data)) for _, kind, _ in shown))
            everything = any(kind == "a-to-z" or kind == "unknowns" and args.get("files", "all") == "all" for _, kind, args in shown)
            count = len({(name, r.get("id")) for name, kind, args in shown if name for r in rows_shown(kind, args, datasets)})
            out.append("| `%s` | %s | %s%s | %s |" % (
                path, cell(short_clause(meta)), "all of `data/`" if everything else ", ".join("`%s`" % n for n in names[:4]),
                " and others" if len(names) > 4 and not everything else "",
                "outline" if meta.get("status") == "template" else
                "%d record%s" % (count, "" if count == 1 else "s") if count else "text"))
    return "\n".join(out) + "\n"


def kind_name(path):
    """What one record of a data file is, from the file's name: 'systemd unit', 'Python library'."""
    name = os.path.basename(path)[:-5].replace("-", " ")
    if name == "controls and lights":
        return "control or light"
    for ending, instead in (("ies", "y"), ("uses", "us"), ("s", "")):
        if name.endswith(ending):
            name = name[:-len(ending)] + instead
            break
    return name.replace("ros ", "ROS ").replace("python ", "Python ")


def a_to_z(page, datasets, pages):
    """Every named thing in the data files that say 'index: <field>', with a link to where it is shown."""
    spots, found = shown_where(datasets, pages), {}
    for path, data in sorted(datasets.items()):
        for record in records_of(data) if data.get("index") else ():
            name = bare(record.get(data["index"]))
            if isinstance(name, (str, int, float)) and name != NOT_APPLICABLE:  # an unknown name cannot be looked up
                where = home(path, record, page, pages, spots)
                line = kind_name(path) + (", " + where if where else "")
                name = " ".join(str(name).split())
                if name.isdigit() or name in EVERYDAY:
                    name, line = "%s %s" % (kind_name(path), name), where or kind_name(path)
                if line not in found.setdefault(name, []):
                    found[name].append(line)

    def key(name):  # /controller/cmd_vel is looked up as cmd_vel
        last = name.rstrip("/").split("/")[-1] if "/" in name and " " not in name else name
        return re.sub(r"^[^a-z0-9]+|^the ", "", last.lower()) or name
    letters = {}
    for name in sorted(found, key=lambda n: (key(n), n)):
        letter = key(name)[0].upper()
        letters.setdefault(letter if letter.isalpha() else "0-9", []).append(name)
    if "0-9" in letters:
        letters["0-9"] = letters.pop("0-9")  # to the end
    if not letters:
        return "_No named things entered yet._\n"
    out = [" | ".join("[%s](#%s)" % (letter, letter.lower()) for letter in letters)]
    for letter, names in letters.items():
        out += ["", "### %s" % letter, ""]
        out += ["- **%s** -- %s" % ("`%s`" % n if re.search(r"[/_]", n) and "`" not in n else flat(n), "; ".join(found[n]))
                for n in names]
    return "\n".join(out) + "\n"


def progress(page, datasets, pages):
    """How far the spec is. The overview is left out of the count: half of it is generated lists."""
    status = [meta.get("status") for meta, _ in pages.values() if meta and meta.get("part") != "overview"]
    filled, checked = sum(s != "template" for s in status), status.count("checked")
    points = sum(map(len, open_points({"todos": "all"}, page, datasets, pages)[0].values()))
    return ("%s%d of the %d pages outside the overview hold%s more than an outline, and %s "
            "checked against evidence kept here. [%d open points](%s) are listed.\n") % (
        "Early stage: " if 2 * filled < len(status) else "", filled, len(status), "s" if filled == 1 else "",
        "none is" if not checked else "1 is" if checked == 1 else "%d are" % checked,
        points, link("overview/open-questions.md", page))


# ---- references

def cited(body, datasets):
    """Reference id -> the places cited, for everything a page's own text links to and everything
    its shown rows, hazards and problems rest on or name as their documents."""
    out = {}

    def add(ident, place):
        places = out.setdefault(ident, [])
        if place and place not in places:
            places.append(place)
    for ident, place in CITE.findall(CODE.sub("", prose(BLOCK.sub("", body)))):
        add(ident, " ".join(re.sub(r"[()]|\n[ \t]*>", " ", place).split()).strip(" ,;"))
    for _, kind, args in blocks(body):
        for record in rows_shown(kind, args, datasets) if kind in ("table", "entries", "hazards", "problems") else ():
            values = [v for k, v in record.items()
                      if kind not in ("table", "entries") or k in args["columns"].split(",")]
            pointers = as_list(record.get("evidence")) + [v for v in values if isinstance(v, str)]
            for value in filter(is_qualified, values):
                pointers += as_list(value.get("evidence"))
            named = bare(record.get("references"))
            pointers += ["source:%s" % i for i in named] if isinstance(named, list) else []
            for pointer in pointers:
                if str(pointer).startswith("source:"):
                    ident, _, place = pointer[7:].partition(" ")
                    add(ident, flat(place))
    return out


def notice(page):
    return "\nUnofficial reference, not affiliated with Hiwonder; see the [notice](%s).\n" % link("NOTICE.md", page)


def references(page, datasets, pages):
    """The foot of a page: each reference it cites, with the places, and the notice."""
    places, out = cited(pages[page][1], datasets), []
    for r in records_of(datasets.get(REFERENCES, {})):
        if r["id"] in places:
            found = places[r["id"]]
            out.append("- [%s](%s) ([details](%s#%s))%s" % (
                ref_name(r), r["url"], link("overview/references.md", page), r["id"],
                ": " + found[0] if len(found) == 1 else ""))
            items = ["  - %s" % p for p in found] if len(found) > 1 else []
            if len(items) > MAX_LISTED:
                items = ["", "  <details>", "  <summary>%d places cited</summary>" % len(items), "", *items, "", "  </details>", ""]
            out += items
    count = sum(line.startswith("- ") for line in out)
    if count > MAX_REFERENCES_OPEN:  # a long list is for the checker, not for the reader
        out = ["<details>", "<summary>%d documents cited on this page</summary>" % count, "", *out, "", "</details>"]
    return ("\n".join(out).rstrip("\n") + "\n" if out else "_Nothing cited yet._\n") + notice(page)


def reference_list(page, datasets, pages):
    """All references: a short list by kind, then one entry each under its id, the anchor that
    evidence pointers and page text link to."""
    refs = records_of(datasets.get(REFERENCES, {}))
    if not refs:
        return "_No references recorded yet._\n" + notice(page)
    kinds = [(label, sorted((r for r in refs if r["kind"] == kind), key=lambda r: ref_name(r).lower()))
             for kind, label in REFERENCE_KINDS.items()]
    kinds, spots = [(label, rows) for label, rows in kinds if rows], shown_where(datasets, pages)
    out = ["## By kind", "", " | ".join("[%s](#%s) (%d)" % (
        label, re.sub(r"[^a-z -]", "", label.lower()).replace(" ", "-"), len(rows)) for label, rows in kinds), ""]
    for label, rows in kinds:
        out += ["### %s" % label, ""]
        out += ["- [%s](%s) -- [details](#%s)" % (ref_name(r), r["url"], r["id"]) for r in rows] + [""]
    cites = {path: cited(body, datasets) for path, (meta, body) in sorted(pages.items()) if meta and path != page}
    out += ["## Details", ""]
    for r in sorted(refs, key=lambda r: r["id"]):
        out += ["### %s" % r["id"], "", "- **What:** [%s](%s), published by %s" % (flat(r["title"]), r["url"], flat(r["publisher"])),
                "- **Edition read:** %s, read on %s" % (", ".join(
                    flat(r[key]) for key in ("document_number", "version") if r.get(key)), r["date_read"])]
        out += ["- **%s:** %s" % (label, flat(r[key])) for label, key in (
            ("Archived copy", "archive"), ("Covers", "covers"), ("Terms found", "terms")) if r.get(key)]
        if r.get("how_used", "link-only") != "link-only":
            out.append("- **How this spec uses it:** %s" % r["how_used"])
        about = []
        for path, data in sorted(datasets.items()):
            for record in records_of(data):
                named = bare(record.get("references"))
                if isinstance(named, list) and r["id"] in named:
                    where = home(path, record, page, pages, spots)
                    name = next((record[k] for k in (data.get("index"), "name", "function")
                                 if isinstance(record.get(k), str)), record["id"])
                    about.append(flat(name) + (" (%s)" % where if where else ""))
        if about:
            out.append("- **Describes:** %s" % "; ".join(about))
        by = ["[%s](%s)" % (page_title(pages, p), link(p, page)) for p in cites if r["id"] in cites[p]]
        if len(by) > MAX_LISTED:
            out += ["", "<details>", "<summary>Cited by %d pages</summary>" % len(by), ""]
            out += ["- %s" % b for b in by] + ["", "</details>"]
        elif by:
            out.append("- **Cited by:** %s" % "; ".join(by))
        out.append("")
    return "\n".join(out) + notice(page)


def open_points(args, page, datasets, pages):
    """(how to find out -> everything not yet known, number of records looked at). Each point is
    (the file, the record's id, the rest of its line); a page's TODO has no id."""
    wanted = args.get("files", "all")
    found, records_seen = {}, 0
    for path, data in sorted(datasets.items()):
        if wanted != "all" and path not in wanted.split(","):
            continue
        for record in records_of(data):
            if not matches(record, args.get("where")):
                continue
            records_seen += 1
            if record.get("known_by") == "unknown":
                found.setdefault(record.get("find_by"), []).append(
                    ("`%s`" % path, record.get("id"), ": " + flat(record.get("note", "the whole record"))))
            for key, value in record.items():
                if is_unknown(value):
                    found.setdefault(value["unknown"], []).append(
                        ("`%s`" % path, record.get("id"), ", %s%s" % (
                            key.replace("_", " "), ": " + flat(value["note"]) if value.get("note") else "")))
    if args.get("todos") == "all":
        for path, (_, body) in sorted(pages.items()):
            for how, text in todos(body) if "/" in path else ():
                found.setdefault(how, []).append(("[%s](%s)" % (path, link(path, page)), None, ": " + text))
    return found, records_seen


def unknowns(args, page, datasets, pages):
    """Everything not yet known, grouped by how it can be found out: the work list."""
    hows = args["how"].split(",") if args.get("how") else list(FIND_BY)
    found, records_seen = open_points(args, page, datasets, pages)
    if args.get("count"):  # a summary table in place of the lists
        rows = ["| How it can be found out | Open points |", "|---|---|"]
        rows += ["| %s | %d |" % (FIND_BY[how][0][0].upper() + FIND_BY[how][0][1:], len(found.get(how, [])))
                 for how in FIND_BY]
        return "\n".join(rows) + "\n"
    out = []
    for how in hows:
        if found.get(how):
            out.append("**%s** (%d)\n\n" % (FIND_BY[how][0][0].upper() + FIND_BY[how][0][1:], len(found[how])))
            joined = {}  # records of one file that lack the same field for the same reason share a line
            for where, ident, rest in found[how]:
                joined.setdefault((where, rest), []).append(ident)
            out += ["- %s%s%s\n" % (where, " " + ", ".join(map(str, ids)) if ids[0] else "", rest)
                    for (where, rest), ids in joined.items()]
            out.append("\n")
    if out:
        return "".join(out).rstrip("\n") + "\n"
    if not records_seen:
        return "_No records entered yet; what is missing is in the list below._\n"
    return "_No value in the records entered so far is marked unknown._\n"


def paste_block(args, page, datasets, pages):
    """Text for another project: the critical hazards in short form, each with the web address of its full text."""
    lines = ["```markdown", "## Hiwonder ROSpider",
             "Facts about this robot are in the ROSpider spec, a separate repository:",
             SPEC_URL,
             "Before writing code for the robot, read AGENTS.md in THAT repository and look values up",
             "there; do not answer from memory. The spec is still being filled in: something missing",
             "from it is not recorded yet, which does not mean the robot lacks it.", ""]
    lines += ["Can injure someone or damage the robot; read the full text, with the safe way, before you go near it:"]
    lines += ["- HAZARD: %s Full text: %s/blob/main/%s" % (flat(h.get("short") or h["do_not"]), SPEC_URL,
                                                          full_text(h, "llms.txt", pages))
              for h in hazards_shown({"severity": "critical"}, datasets)]
    return "\n".join(lines + ["```"]) + "\n"


def llms_txt(datasets, pages):
    out = ["# ROSpider spec", "",
           "> Independent, unofficial technical reference for the Hiwonder ROSpider six-legged robot:",
           "> hardware, programming interfaces and software, each fact marked with where the part comes",
           "> from and how the fact is known.", "",
           "Status: draft. Most pages are filled in; a value that nobody has read is marked unknown.",
           "Something missing here is not recorded yet; that does not mean the robot lacks it.", "",
           "Read [AGENTS.md](AGENTS.md) first: it holds the rules for using a value and for changing",
           "this spec (also [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md),",
           "[NOTICE.md](NOTICE.md)). A value marked inferred must not be used to set or wire anything;",
           "a value marked unknown means stop and ask.", ""]
    out += ["In short; each in full, with the safe way, in [overview/hazards.md](overview/hazards.md):", ""]
    out += ["- HAZARD (%s): %s" % (severity, flat(h.get("short") or h["do_not"]))
            for severity in ("critical", "caution") for h in hazards_shown({"severity": severity}, datasets)]
    out += ["", "## What programmers get wrong on this robot", "",
            "What to do about each is in [AGENTS.md](AGENTS.md).", ""]
    out += ["- %s" % flat(p["title"]) for p in rows_shown("traps", {}, datasets)]
    for part in PARTS:
        rows = part_pages(pages, part)
        if rows:
            out += ["", "## %s" % part_name(part), ""]
            out += ["- [%s](%s): %s%s" % (title, path, flat(meta.get("description", "")),
                                          " (outline)" if meta.get("status") == "template" else "")
                    for _, title, path, meta in rows]
    out += ["", "## Data files", "", "Exact values, one record per item; each file explains its own fields at the top.", ""]
    out += ["- [%s](%s): %s" % (path, path, flat(data.get("about", "")))
            for path, data in sorted(datasets.items()) if records_of(data)]
    empty = [path for path, data in sorted(datasets.items()) if not records_of(data)]
    if empty:
        out += ["", "No records yet: %s." % ", ".join(empty)]
    return "\n".join(out) + "\n"


def folded(text, position):
    """True inside <details>."""
    return text.rfind("<details>", 0, position) > text.rfind("</details>", 0, position)


def fill(path, text, datasets, pages):
    """The page with every generated block filled in again."""
    found, said = list(BLOCK.finditer(text)), set()

    def one(match):
        _, kind, args = next(blocks(match.group(0)))
        body = {
            "table": lambda: table(args, path, datasets),
            "entries": lambda: entries(args, path, datasets, pages),
            "hazards": lambda: hazards(args, path, datasets, pages),
            "problems": lambda: problems(args, path, datasets),
            "traps": lambda: traps(args, path, datasets),
            "conflicts": lambda: conflicts(args, path, datasets),
            "words": lambda: words(args, path),
            "index": lambda: index(args, path, datasets, pages),
            "a-to-z": lambda: a_to_z(path, datasets, pages),
            "progress": lambda: progress(path, datasets, pages),
            "references": lambda: references(path, datasets, pages),
            "reference-list": lambda: reference_list(path, datasets, pages),
            "unknowns": lambda: unknowns(args, path, datasets, pages),
            "paste-block": lambda: paste_block(args, path, datasets, pages),
        }[kind]()
        if kind == "table" and body.endswith(INCOMPLETE + "\n"):
            if args["file"] in said:
                body = body[:-len(INCOMPLETE) - 1].rstrip("\n") + "\n"
            said.add(args["file"])
        return "" if body == EMPTY and folded(text, match.start()) else body
    bodies = [one(match) for match in found]
    for n, (this, after) in enumerate(zip(found, found[1:])):
        if re.fullmatch(r"_.*_\n", bodies[n]) and bodies[n] == bodies[n + 1] \
                and not re.sub(r"(?m)^#+ .*$", "", text[this.end():after.start()]).strip():
            bodies[n] = ""  # empty blocks with nothing but headings between them: the last one says it for all
    bodies = iter(bodies)
    return BLOCK.sub(lambda match: match.group(1) + next(bodies) + match.group(4), text)


# ---------------------------------------------------------------- checking pages and files

def anchors(text):
    """The anchor names GitHub gives to the headings of a page."""
    return set(re.findall(r'<a (?:id|name)="([^"]+)"', text)) | {h[3] for h in headings(text)}


def check_meta(path, meta):
    """Errors in the page information of a page of the spec."""
    if not meta:
        return ["%s: must start with its page information, an HTML comment holding %s (see CONTRIBUTING.md)"
                % (path, ", ".join(PAGE_KEYS))]
    bad = ["%s: page information: '%s' is not one of %s" % (path, key, ", ".join(PAGE_KEYS))
           for key in meta if key not in PAGE_KEYS]
    for key in ("title", "description"):
        if not isinstance(meta.get(key), str) or not meta[key].strip():
            bad.append("%s: page information needs '%s' as text (a number or a date needs quotes)" % (path, key))
        elif "\n" in meta[key].strip():
            bad.append("%s: page information '%s' must be one line" % (path, key))
    if len(short_clause(meta)) > MAX_SHORT:
        bad.append("%s: the description needs a short clause of at most %d characters before ' -- '; the indexes print it"
                   % (path, MAX_SHORT))
    if meta.get("part") != path.split("/")[0]:
        bad.append("%s: page information 'part' must be the folder's name, %s" % (path, path.split("/")[0]))
    if meta.get("status") not in STATUS:
        bad.append("%s: page information 'status' must be one of %s" % (path, ", ".join(STATUS)))
    if type(meta.get("order", 0)) is not int:
        bad.append("%s: page information 'order' must be a whole number" % path)
    if not isinstance(meta.get("group", ""), str):
        bad.append("%s: page information 'group' must be text" % path)
    return bad


def check_places(pages, datasets, files):
    """Errors of a repository whose indexes or lists would miss something: a required block that
    is gone, a page without its references block, a data file or record that no page shows, a page
    that no index and no README leads to."""
    need = {"README.md": "index form=short", "AGENTS.md": "index form=table", "overview/index.md": "a-to-z",
            "overview/references.md": "reference-list"}
    need.update({part + "/README.md": "index part=" + part for part in PARTS})
    pages = {path: (meta, blank(body, FENCE)) for path, (meta, body) in pages.items()}  # a block in a code fence is an example
    held = {path: [m.group(2) for m in BLOCK.finditer(body)] for path, (_, body) in pages.items()}
    bad = ["%s: must hold the block <!-- BEGIN GENERATED %s --> with its END line" % (path, block)
           for path, block in need.items() if block not in held.get(path, [])]
    for path, (meta, body) in pages.items():
        if meta and path != "overview/references.md" and (held[path].count("references") != 1 or not re.search(
                r"^## References\n\s*<!-- BEGIN GENERATED references -->\n(?:(?!<!-- ).*\n)*<!-- END GENERATED -->\s*\Z", body, re.M)):
            bad.append("%s: must end with the section '## References', which holds only the block "
                       "<!-- BEGIN GENERATED references --> with its END line" % path)
    views = [(block_file(kind, args), kind, args) for _, body in pages.values() for _, kind, args in blocks(body)]
    shown = {(name, r.get("id")) for name, kind, args in views if name for r in rows_shown(kind, args, datasets)}
    for path, data in datasets.items():
        if path not in {name for name, _, _ in views}:
            bad.append("%s: no page shows this data file; add a table block to the page it belongs to" % path)
        else:
            bad += ["%s: %s: no block on any page shows this record; add a table whose where= selects it" % (path, r.get("id"))
                    for r in records_of(data) if (path, r.get("id")) not in shown]

    def leads_to(page):
        return {os.path.normpath(os.path.join(os.path.dirname(page), target.split("#")[0])).replace(os.sep, "/")
                for target in LINK.findall(CODE.sub("", pages.get(page, ("", ""))[1]))}
    for path in files:
        folder = path.split("/")[0]
        if re.fullmatch(r"[^/]+\.md|[^./][^/]*/README\.md", path):
            if path not in ("README.md", "CLAUDE.md") and path not in leads_to("README.md"):
                bad.append("README.md: must link to %s" % path)
        elif path in pages and folder in PARTS and path.endswith("/README.md"):
            bad.append("%s: only the folder %s/ itself has a README.md; give this page a name of its own and page "
                       "information, so that the indexes list it" % (path, folder))
        elif path in pages and folder not in PARTS + (".github",) and path not in leads_to(folder + "/README.md"):
            bad.append("%s: no index lists a page outside %s; link to it from %s/README.md" % (path, ", ".join(PARTS), folder))
    return bad


def check_links(path, text, files):
    """Errors in the links of a page."""
    bad = []
    body = prose(text)
    for target in LINK.findall(CODE.sub("", body)):
        if re.match(r"[a-z]+:", target):
            continue
        file_part, _, anchor = target.partition("#")
        there = os.path.normpath(os.path.join(os.path.dirname(path), file_part)).replace(os.sep, "/") \
            if file_part else path
        if target.startswith("/") or there.startswith(".."):
            bad.append("%s: link to %s leaves the repository" % (path, target))
        elif there not in files and not os.path.isdir(os.path.join(ROOT, there)):
            bad.append("%s: link to %s leads nowhere" % (path, target))
        elif anchor and there.endswith(".md") and (there == path or os.path.isfile(os.path.join(ROOT, there))) \
                and anchor not in anchors(text if there == path else read(there)):
            bad.append("%s: link to %s names a heading that does not exist" % (path, target))
    return bad


def check_names(path, text, files):
    """Errors in the names of this repository's files that a page or data file writes out."""
    named = set(OWN_PATH.findall(LINK.sub("]", prose(text))))
    return ["%s: names the file %s, which does not exist (a path on the robot or in the maker's code is written "
            "from its root, with a slash first)" % (path, name) for name in sorted(named) if name not in files]


def check_page(path, text, meta, files, datasets=None):
    bad = []
    lines = BLOCK.sub("", text).count("\n")  # generated lists and tables do not count
    if lines > MAX_PAGE_LINES:
        bad.append("%s: %d lines of its own; split it by subject (limit %d)" % (path, lines, MAX_PAGE_LINES))
    bad += check_links(path, text, files)
    own = blank(text, BLOCK, FENCE)
    if meta:
        body = page_info(text, path)[1]
        if [h[2] for h in headings(body) if h[1] == 1] != [meta.get("title")] or not body.lstrip().startswith("# "):
            bad.append("%s: the page information must be followed by '# %s', the title, and no second heading of that level"
                       % (path, meta.get("title")))
    if INDIRECT.search(CODE.sub("", own)):
        bad.append("%s: write every link as [text](target); the checks read no other form" % path)
    for ref in records_of((datasets or {}).get(REFERENCES, {})):
        if str(ref.get("url")).rstrip("/") in [u.rstrip("/.,;:") for u in URL.findall(CODE.sub("", own))]:
            bad.append("%s: %s is the reference '%s'; link to its entry, references.md#%s, instead"
                       % (path, ref["url"], ref["id"], ref["id"]))
    for match in TODO.finditer(own):
        above = [h[2] for h in headings(text) if h[0] < match.start() and h[1] <= 2]
        if not above or above[-1] != "Open questions":
            bad.append("%s: a TODO line stands only under '## Open questions'; move '%s'" % (path, match.group(0)[:60]))
        elif own.rfind("<details>", 0, match.start()) <= own.rfind("</details>", 0, match.start()) \
                or "</details>" not in own[match.start():]:
            bad.append("%s: a TODO line stands inside the <details> list; move '%s'" % (path, match.group(0)[:60]))
    found = todos(text)
    for how, _ in found:
        if how not in FIND_BY:
            bad.append("%s: TODO(%s) -- the word in brackets must be one of %s" % (path, how, ", ".join(FIND_BY)))
    if BAD_TODO.search(CODE.sub("", prose(BLOCK.sub("", text)))):
        bad.append("%s: an open point is written 'TODO(<how to find out>): what is missing'; "
                   "this page has one in another form" % path)
    if meta.get("status") == "checked":
        if found:
            bad.append("%s: status is 'checked' but the page still has TODO lines" % path)
        for _, kind, args in blocks(text):
            if kind in ("table", "entries") and datasets and any(
                    "pending:" in str(r) for r in rows_shown(kind, args, datasets)):
                bad.append("%s: status is 'checked' but a record shown from %s rests on pending evidence"
                           % (path, args["file"]))
    return bad


def check_blocks(path, text, datasets, files=(), groups={}):
    """Errors in the generated blocks of a page: a marker without its partner, or a file,
    field, argument or word that does not exist."""
    bad = []
    if len(MARKER.findall(text)) != 2 * len(BLOCK.findall(text)):
        return ["%s: a BEGIN GENERATED line without its END line, or the reverse; each marker stands "
                "alone on its line, with nothing before or after it" % path]
    for match in BLOCK.finditer(text):
        words = match.group(2).split()
        where = "%s: block '%s'" % (path, match.group(2)[:60])
        if words[0] not in BLOCK_ARGS or any("=" not in w for w in words[1:]):
            bad.append("%s: not a known kind of block, or an argument without '='" % where)
            continue
        args = dict(w.split("=", 1) for w in words[1:])
        mine = ["%s: '%s' is not an argument of a %s block" % (where, a, words[0])
                for a in args if a not in BLOCK_ARGS[words[0]]]
        named = [f for f in args.get("files", args.get("file", "")).split(",") if f and f != "all"]
        mine += ["%s: data file %s does not exist" % (where, f) for f in named if f not in datasets]
        if words[0] == "index" and ("part" in args) == ("form" in args):
            mine.append("%s: needs either part= or form=" % where)
        if "group" in args and args["group"] not in groups.get(args.get("part"), ()):
            mine.append("%s: no page of that part has the group '%s'" % (where, args["group"].replace("-", " ")))
        for key, allowed in (("part", PARTS), ("form", {"index": ("short", "table"), "hazards": ("short", "evidence"),
                                                        "words": ("may",)}.get(words[0], ())),
                             ("list", ("origin", "known_by", "find_by")), ("severity", ("critical", "caution"))):
            if key in args and args[key] not in allowed:
                mine.append("%s: %s must be %s" % (where, key, " or ".join(allowed)))
        if words[0] == "words" and "list" not in args:
            mine.append("%s: needs list=" % where)
        if words[0] == "problems" and not args:
            mine.append("%s: needs kind= or page=" % where)
        if words[0] in ("problems", "hazards") and files and args.get("page", "README.md") not in files:
            mine.append("%s: page %s does not exist" % (where, args["page"]))
        mine += ["%s: '%s' is not a way to find out" % (where, h)
                 for h in args.get("how", "").split(",") if h and h not in FIND_BY]
        if words[0] == "hazards" and "id" in args and not hazards_shown({"id": args["id"]}, datasets):
            mine.append("%s: no hazard has the id %s" % (where, args["id"]))
        if words[0] in ("table", "entries") and ("file" not in args or "columns" not in args):
            mine.append("%s: a block of this kind needs file= and columns=" % where)
        if not mine and named:
            if words[0] == "table" and len(args["columns"].split(",")) > MAX_COLUMNS:
                mine.append("%s: more than %d columns; split the table" % (where, MAX_COLUMNS))
            pairs = [c.partition(":") for c in args.get("where", "").split(",") if c]
            names = (args["columns"].split(",") if words[0] in ("table", "entries") else []) + [p[0] for p in pairs]
            names += [args[k] for k in ("sort", "lead") if args.get(k)] + [c for c in args.get("code", "").split(",") if c]
            for f in named:
                fields = datasets[f].get("fields") or {}
                mine += ["%s: '%s' is not a field of %s" % (where, n, f)
                         for n in names if n not in fields and n not in COMMON]
                for key, _, wanted in pairs:
                    allowed = (fields.get(key) or {}).get("values")
                    if allowed and wanted not in [plain(v) for v in allowed]:
                        mine.append("%s: '%s' is not an allowed value of %s" % (where, wanted, key))
                    if key == "page" and files and wanted not in files:
                        mine.append("%s: page %s does not exist" % (where, wanted))
        bad += mine
    return bad


def check_text(path, text, private_words=(), ascii_only=True):
    """Errors that hold for every text file: plain ASCII, nothing private. Line 0 is the path."""
    bad = []
    capture = path.startswith("evidence/")
    for number, line in enumerate([path] + text.split("\n")):
        if ascii_only and any(ord(c) > 127 for c in line):
            bad.append("%s:%d: not plain ASCII" % (path, number))
        for label, pattern in PRIVATE_PATTERNS:
            for found in pattern.findall(line):
                if not re.fullmatch(r"(?:00[:-]?){6}|(?i:ff[:-]?){6}", found):
                    bad.append("%s:%d: looks like a %s" % (path, number, label))
        for found in ADDRESS.finditer(line):
            address = found.group(0)
            if line[:found.start()].rstrip().lower().endswith(("section", "sections", "version")):
                continue  # a section or version number written out as such
            if capture and (not HOME_RANGE.match(address) or VERSION_BEFORE.search(line[:found.start()])
                            or VERSION_AFTER.match(line[found.end():])):
                continue  # a version number in a package list
            if not ALLOWED_ADDRESS.match(address) and all(int(p) < 256 for p in address.split(".")):
                bad.append("%s:%d: network address %s; only placeholders and the maker's hotspot network may "
                           "appear (a section or version number passes when the word 'section' or 'version' "
                           "stands before it)" % (path, number, address))
        low = line.lower()
        for word in private_words:
            if word in low:
                bad.append("%s:%d: holds a word from .private-words" % (path, number))
    return bad


def remarks_on(path, text):
    """What is pointed out about a page and does not fail the check."""
    out, long = [], []
    for line in prose(text).split("\n"):
        if line.startswith("|"):
            cells = [re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", c).strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
            long += [cells[0][:40] for c in cells if len(c) > MAX_CELL]
    if long:
        out.append("%s: %d table cell(s) over %d characters; move the detail to the record's note (rows: %s)"
                   % (path, len(long), MAX_CELL, "; ".join(dict.fromkeys(long))))
    bare, lines = [], [line for line in text.split("\n") if line.strip()]
    for line, after in zip(lines, lines[1:]):  # a table needs the sentence that says which question it answers
        if re.match(r"#{2,6} ", line) and line.strip() != "## References" and after.startswith(("|", "<!-- BEGIN GENERATED")):
            bare.append(line.lstrip("# ").strip()[:40])
    if bare:
        out.append("%s: %d heading(s) followed directly by a table or generated block; say first what it shows (%s)"
                   % (path, len(bare), "; ".join(bare[:4]) + ("; ..." if len(bare) > 4 else "")))
    for match in re.finditer(r"<details>\n<summary>([^\n]*)</summary>\n(.*?)</details>", prose(text), re.S):
        if not re.sub(r"<!--.*?-->|\s", "", match.group(2), flags=re.S):
            out.append("%s: the fold '%s' opens on nothing; remove it until there is a record" % (path, match.group(1)))
    return out


# ---------------------------------------------------------------- main

def build(check):
    files = walk()
    bad, datasets, pages = [], {}, {}
    for path in files:
        if path.startswith("data/") and not path.endswith(".yaml"):
            bad.append("%s: data files end in .yaml" % path)
        elif path.startswith("data/"):
            try:
                datasets[path] = load(read(path)) or {}
            except (yaml.YAMLError, ValueError) as err:  # ValueError: a date that does not exist
                sys.exit("%s is not valid YAML: %s" % (path, " ".join(str(err).split())))
    sources_known = {r.get("id") for r in records_of(datasets.get(REFERENCES))}
    for path, data in datasets.items():
        bad += check_data(path, data, sources_known)
    bad += check_references(datasets)
    if not bad:
        bad += check_refs(datasets, set(files))
    for record in records_of(datasets.get("data/software/weaknesses.yaml", {})):
        if record.get("disclosure") in ("published-with-maker", "published-after-wait") and (
                record.get("maker_status") == "not-told" or not is_date(record.get("maker_told_on"))):
            bad.append("data/software/weaknesses.yaml: %s: this disclosure needs the day the maker was told "
                       "(see SECURITY.md)" % record.get("id"))
    for path in files:
        if path.endswith(".md") and not path.startswith(("upstream/", "evidence/")):
            try:
                pages[path] = page_info(read(path), path)
            except (yaml.YAMLError, ValueError) as err:
                sys.exit("%s: the page information is not valid YAML (a colon in a value needs quotes): %s"
                         % (path, " ".join(str(err).split())))
            if path.split("/")[0] in PARTS and os.path.basename(path) != "README.md":
                bad += check_meta(path, pages[path][0])
    names = {}
    for path in pages:
        if os.path.basename(path) != "README.md":
            names.setdefault(os.path.basename(path), []).append(path)
    bad += ["%s: file name used more than once" % ", ".join(paths) for paths in names.values() if len(paths) > 1]

    private_file = os.path.join(ROOT, ".private-words")
    private_words = []
    if os.path.exists(private_file):
        with open(private_file, encoding="utf-8") as fh:
            private_words = [w.strip().lower() for w in fh if w.strip()]
    else:
        print("note: no .private-words file, so the owner's own names are not checked for (one private "
              "name, network name or serial number per line; the file is never committed)")

    groups = {part: {group.replace(" ", "-") for group, *_ in part_pages(pages, part)} for part in PARTS}
    for path in pages:
        bad += check_blocks(path, read(path), datasets, set(files), groups)
    for hazard in records_of(datasets.get("data/hazards.yaml", {})):  # a hazard is stated where it applies
        place = hazard.get("page")
        if place in pages and not any(
                kind == "hazards" and args.get("form") != "evidence" and hazard in hazards_shown(args, datasets)
                for _, kind, args in blocks(pages[place][1])):
            bad.append("%s: hazard '%s' names this page, but no hazards block on it shows that hazard"
                       % (place, hazard.get("id")))
    stale = []
    if not bad:  # pages cannot be filled from broken data or broken blocks
        outputs = {path: read(path) for path in pages}
        as_read = dict(outputs)  # to notice a page that someone edits while this runs
        for _ in range(2):  # twice: a generated heading can change the anchor of a later one, which others link to
            outputs = {path: fill(path, text, datasets, pages) for path, text in outputs.items()}
            pages = {path: page_info(text, path) for path, text in outputs.items()}
        for path, text in outputs.items():
            for line in remarks_on(path, text):
                print("note: " + line)
        used = {ident for path, (meta, body) in pages.items() if meta for ident in cited(body, datasets)}
        idle = [r["id"] for r in records_of(datasets.get(REFERENCES, {})) if r.get("how_used") == "restated" and r["id"] not in used]
        if idle:
            print("note: %s: says 'restated' but no page cites it: %s" % (REFERENCES, ", ".join(idle)))
        outputs["llms.txt"] = llms_txt(datasets, pages)
        for path, text in outputs.items():
            old = read(path) if os.path.exists(os.path.join(ROOT, path)) else None
            if text != old:
                if not check and path in as_read and old != as_read[path]:
                    print("note: %s was edited while this ran and is left alone; run again" % path)
                    continue
                stale.append(path)
                if not check:
                    with open(os.path.join(ROOT, path), "w", encoding="utf-8", newline="\n") as fh:
                        fh.write(text)
    if not bad:
        bad += check_places(pages, datasets, files)
    if check:
        bad += ["%s: generated text is out of date; run python3 tools/build.py" % p for p in stale]

    files = walk()
    for path in files:
        if path.lower().endswith(FORBIDDEN_TYPES):
            bad.append("%s: this kind of file is linked to, never stored here (see NOTICE.md)" % path)
        elif not path.lower().endswith(PICTURES):
            text = read(path)
            bad += check_text(path, text, private_words,
                              not path.startswith(("evidence/", "upstream/", "LICENSES/")))  # verbatim copies
            if path == "llms.txt":
                bad += check_links(path, text, set(files))
            if path in pages or path in datasets:
                bad += check_names(path, text, set(files))
            if path in pages:
                bad += check_page(path, text, pages[path][0], set(files), datasets)
        else:
            if any(word in path.lower() for word in private_words):
                bad.append("%s: the file name holds a word from .private-words" % path)
            with open(os.path.join(ROOT, path), "rb") as fh:
                head = fh.read()
            if b"Exif\x00" in head or b"ns.adobe.com/xap" in head or b"Photoshop 3.0" in head:
                bad.append("%s: the picture carries hidden data (camera, date, perhaps a place); remove it "
                           "(see CONTRIBUTING.md, Photographs)" % path)
            listed = {r.get("file") for r in records_of(datasets.get("data/hardware/photographs.yaml", {}))}
            if path.startswith("images/") and path not in listed:
                bad.append("%s: no record in data/hardware/photographs.yaml names this picture" % path)
    for line in bad:
        print(line)
    print("%d problem(s); %d data file(s), %d page(s)%s" % (
        len(bad), len(datasets), len(pages), "" if check or bad else "; %d file(s) rewritten" % len(stale)))
    return 1 if bad else 0


def self_test():
    global ROOT
    keep = ROOT

    def put(path, text):
        os.makedirs(os.path.dirname(os.path.join(ROOT, path)), exist_ok=True)
        with open(os.path.join(ROOT, path), "w", encoding="utf-8") as fh:
            fh.write(text)

    with tempfile.TemporaryDirectory() as tmp:
        ROOT = tmp
        data = {
            "about": "One record per servo.",
            "require": ["origin"],
            "fields": {"servo_id": {"type": "integer", "meaning": "bus ID", "required": True},
                       "model": {"type": "string", "meaning": "model name"},
                       "speed": {"type": "number", "meaning": "speed", "label": "Speed (deg/s)"}},
            "records": [{"id": "servo-1", "servo_id": 1, "origin": "off-the-shelf",
                         "model": {"unknown": "teardown-photo", "note": "read the label"},
                         "speed": {"value": 60, "known_by": "inferred", "reason": "same as servo 2",
                                   "evidence": "pending: a measurement"},
                         "note": "runs <hot>", "conflict": "the manual says 50",
                         "known_by": "measured", "evidence": ["pending: a reading"]}],
        }
        assert check_data("data/servos.yaml", data, set()) == []
        page = "hardware/servos.md"
        datasets = {"data/servos.yaml": data}
        args = {"file": "data/servos.yaml", "columns": "servo_id,model,speed,origin,known_by"}
        got = table(args, page, datasets)
        assert "| Servo id | Model | Speed (deg/s) | Origin | Known by |" in got, got
        assert "| 1 | unknown (photograph it during the teardown) | 60 (inferred) | off the shelf | measured |" in got, got
        assert show({"model": {"unknown": "saved-files"}}, "model", page) == "not written up yet"
        assert "- **1:** runs &lt;hot> Another source says: the manual says 50" in got, got
        assert "not complete yet" in got and "not complete" not in table(dict(args, notes="no"), page, datasets)
        assert table(dict(args, where="servo_id:2"), page, datasets).startswith("_Not entered yet._")
        named = {"data/calls.yaml": {"records": [{"id": "c", "name": "Board.beep", "call": "`beep(freq, on=0.1)`",
                                                  "purpose": "Sounds the buzzer.", "hazards": NOT_APPLICABLE,
                                                  "arguments": ["freq -- Hz", "on"], "note": "Returns at once."}]}}
        got = entries({"file": "data/calls.yaml", "columns": "call,arguments,hazards", "lead": "purpose", "code": "call"},
                      page, named, {})
        assert got == ("#### `Board.beep`\n\nSounds the buzzer.\n\n- **Call:** `beep(freq, on=0.1)`\n- **Arguments:**\n"
                       "  - `freq` -- Hz\n  - `on`\n\nReturns at once.\n"), got
        assert slug("`Board.beep`") == "boardbeep"
        assert "| 1 |" in table(dict(args, where="model:x"), page, datasets)  # an unknown value passes a filter
        work = unknowns({}, page, datasets, {})
        assert "**Photograph it during the teardown** (1)" in work and "servo-1, model: read the label" in work, work
        assert "No records entered yet" in unknowns({"files": "data/none.yaml"}, page, datasets, {})
        assert "the manual says 50" in conflicts({}, page, datasets)

        alike = {"data/a.yaml": {"records": [
            {"id": "p%d" % n, "pin": n, "known_by": "inferred", "reason": "same header", "note": note, "use": {
                "unknown": "robot-on", "note": "meter"}} for n, note in ((1, "3.3 V"), (2, "3.3 V"), (3, "5 V"))]}}
        got = table({"file": "data/a.yaml", "columns": "pin"}, page, alike)  # equal remarks share a line
        assert "- **1, 2:** 3.3 V Reasoning: same header\n- **3:** 5 V" in got, got
        got = unknowns({}, page, alike, {})  # and so do equal unknowns, which still count one by one
        assert "(3)" in got and "- `data/a.yaml` p1, p2, p3, use: meter\n" in got, got

        broken = {"about": "x", "fields": {"model": {"type": "string", "meaning": "m"},
                                           "kind": {"type": "string", "meaning": "m", "must_be_known": True}},
                  "records": [{"id": "a", "model": "unknown", "known_by": "guessed"},
                              {"id": "a", "model": 3, "known_by": "measured"},
                              {"id": "b", "known_by": "inferred", "evidence": ["nowhere/x.txt"], "colour": 1},
                              {"id": "c", "known_by": ["measured"], "kind": "n/a", "note": 5,
                               "model": {"unknown": ["robot-on"]}},
                              {"id": "d", "known_by": "measured", "evidence": "pending:", "kind": {"unknown": "robot-on"}}]}
        errors = "\n".join(check_data("data/x.yaml", broken, set()))
        for expected in ("known_by is 'guessed'", "never a bare 'unknown'", "id used twice", "should be string",
                         "needs evidence", "needs a reason", "must start with one of", "'colour' is not a field",
                         "c.kind: must be a plain, known value", "d.kind: must be a plain, known value",
                         "note must be text", "names nothing", "write {unknown:"):
            assert expected in errors, (expected, errors)
        yes_no = {"about": "x", "fields": {"state": {"type": "string", "meaning": "m", "values": [False, "on"]}}}
        assert "put it in quotes" in "\n".join(check_data("data/x.yaml", yes_no, set()))
        try:
            load("a: 1\na: 2\n")
            raise AssertionError("a key written twice was accepted")
        except yaml.YAMLError:
            pass

        mac = ":".join(["0a", "1b", "2c", "3d", "4e", "5f"])
        home = ".".join(["10", "1", "2", "3"])
        assert len(check_text("x.md", "addr %s at %s and 192.168.149.1" % (mac, home), ["myword"])) == 2
        assert len(check_text("x.md", "joined MyWord today", ["myword"])) == 1
        assert len(check_text("evidence/myword.txt", "nothing", ["myword"])) == 1
        assert check_text("x.md", "kernel 4.9.337, L4T 32.7.6, mask 255.255.0.0, section 1.3.5.3") == []
        for sample in ("$" + "y$j9T$abcdefgh$xyz", "ssh-ed25519 " + "AAAAC3", "ecdsa-sha2-nistp256 " + "AAAAE2",
                       "ps" + "k=hunter2secret", "fe" + "80::1", mac.replace(":", "-")):
            assert check_text("x.txt", sample), sample
        version = ".".join(["8", "2", "1", "9"])
        assert check_text("evidence/a.txt", "libx\t%s\tarm64 and 1:%s-1ubuntu2" % (version, home)) == []
        assert len(check_text("evidence/a.txt", "inet %s/24 and %s:8080" % (home, home))) == 2
        assert check_text("evidence/a.txt", "caf\u00e9", ascii_only=False) == [] and check_text("a.md", "caf\u00e9")

        text = ("<!--\ntitle: T\ndescription: \"D -- more\"\npart: hardware\nstatus: template\n-->\n# T\n"
                "<!-- BEGIN GENERATED table file=data/servos.yaml columns=servo_id,origin -->\nold\n"
                "<!-- END GENERATED -->\n## Open questions\n- TODO(robot-on): read it\n- TODO(soon): bad\n[x](missing.md)\n")
        meta, _ = page_info(text)
        assert meta["part"] == "hardware" and check_meta(page, meta) == []
        assert check_meta(page, {"title": 2026, "part": "api"}) and check_meta(page, {})
        errors = "\n".join(check_meta(page, dict(meta, description="x" * 81 + " -- y", order="1", grup="g")))
        assert "short clause" in errors and "whole number" in errors and "'grup'" in errors, errors
        filled = fill(page, text, datasets, {page: page_info(text)})
        assert "| 1 | off the shelf |" in filled and "old" not in filled, filled
        errors = "\n".join(check_page(page, text, meta, {page}))
        assert "TODO(soon)" in errors and "missing.md leads nowhere" in errors, errors
        assert anchors("# A b\n## `/x/y_z` (topic)\n## A b ##\n") == {"a-b", "xy_z-topic", "a-b-1"}
        errors = "\n".join(check_page(page, text + "[y](#nope) [z](/etc) `t[i](x)`\n- TODO: later\n", meta, {page}))
        assert "#nope names a heading that does not exist" in errors and "/etc leaves the repository" in errors
        assert "in another form" in errors and "(x)" not in errors, errors
        errors = "\n".join(check_page(page, text.replace("## Open questions", "## Chips"), meta, {page}))
        assert "stands only under '## Open questions'" in errors, errors
        folded = "<details>\n\n- TODO(robot-on): read it\n\n</details>\n"
        listed = text.split("- TODO(robot-on)")[0] + folded
        assert check_page(page, listed, meta, {page}) == [], check_page(page, listed, meta, {page})
        assert "inside the <details> list" in "\n".join(check_page(page, listed + "- TODO(robot-on): outside\n", meta, {page}))
        for heading_now in ("# Other\n", "", "Text.\n# T\n", "# T\n# More\n"):  # the title is the heading, alone and first
            assert "must be followed by '# T'" in "\n".join(check_page(page, listed.replace("# T\n", heading_now, 1), meta, {page}))
        assert "no other form" in "\n".join(check_page(page, listed + "[a]: servos.md\n", meta, {page}))
        names = check_names(page, "`overview/nope.md`, `hardware/servos.md`, `/opt/software/x.py`, `api/<part>.md`, [x](api/no.md)", {page})
        assert len(names) == 1 and "overview/nope.md" in names[0], names
        assert blank("a\n```\nb\n", FENCE) == "a\n   \n \n"  # a fence left open runs to the end of the page
        wrapped = "- TODO(robot-on): read the [rate](x.md) of\n  30.5 topics, run `a | b`.\n- next\n| TODO(ask-maker): why | b |\n"
        assert todos(wrapped) == [("robot-on", "read the rate of 30.5 topics, run `a | b`."), ("ask-maker", "why")], todos(wrapped)
        checked = text.replace("status: template", "status: checked")
        errors = "\n".join(check_page(page, checked, page_info(checked)[0], {page}, datasets))
        assert "still has TODO lines" in errors and "rests on pending evidence" in errors, errors

        def block(inner):
            return "<!-- BEGIN GENERATED %s -->\n<!-- END GENERATED -->\n" % inner
        errors = "\n".join(check_blocks(page, block("table file=data/none.yaml columns=a") +
                                        block("table file=data/servos.yaml columns=servo_id,colour") +
                                        block("table file=data/servos.yaml columns=servo_id wher=servo_id:1") +
                                        block("hazards severity=critcal") + block("index") + block("words list=x") +
                                        block("problems"), datasets))
        for expected in ("data/none.yaml does not exist", "'colour' is not a field", "'wher' is not an argument",
                         "severity must be critical or caution", "either part= or form=", "list must be origin or known_by or find_by",
                         "needs kind= or page="):
            assert expected in errors, (expected, errors)
        assert "without its END line" in check_blocks(page, "<!-- BEGIN GENERATED traps -->\nKEEP\n" + block("traps"), datasets)[0]
        data["records"].append(dict(data["records"][0], id="servo-2", servo_id=2, model="n/a"))
        assert check_data("data/servos.yaml", data, set()) == []
        got = table(dict(args, sort="model"), page, datasets)
        assert "does not apply" in got and got.index("| 2 |") < got.index("| 1 |"), got
        lists = {"about": "x", "fields": {"reach": {"type": "list", "meaning": "m", "values": ["usb", "hotspot"]},
                                          "port": {"type": "string", "meaning": "m"}},
                 "records": [{"id": "a", "port": "900", "reach": ["usb", "moon"], "known_by": "measured", "evidence": "pending: e"},
                             {"id": "b", "port": "22", "reach": [{"x": 1}], "known_by": "measured", "evidence": "pending: e"},
                             {"id": "c", "port": "8080", "reach": ["usb"], "known_by": "measured", "evidence": "pending: e"}]}
        errors = "\n".join(check_data("data/p.yaml", lists, set()))
        assert "'moon' is not one of" in errors and "every entry of a list" in errors, errors
        got = table({"file": "data/p.yaml", "columns": "port", "sort": "port", "notes": "no"}, page, {"data/p.yaml": lists})
        assert got.index("| 22 |") < got.index("| 900 |") < got.index("| 8080 |"), got
        assert matches(lists["records"][0], "reach:usb") and not matches(lists["records"][2], "reach:hotspot")

        # Indexes, words and references, one function at a time.
        def info(title, order=None, group=None, status="draft"):
            meta = {"title": title, "description": title + " short -- and long", "part": "api", "status": status}
            return dict(meta, **({"order": order} if order else {}), **({"group": group} if group else {}))
        some = {"api/a.md": (info("A", 5, "Lists"), ""), "api/b.md": (info("B", 2, "Use"), ""),
                "api/c.md": (info("C", None, "Use", "template"), ""), "api/d.md": (info("D"), "")}
        assert [row[1] for row in part_pages(some, "api")] == ["D", "B", "C", "A"]
        got = index({"part": "api"}, "api/README.md", {}, some)
        assert got.index("(d.md)") < got.index("## Use") < got.index("[C](c.md) -- C short -- and long _(outline)_"), got
        got = index({"form": "short"}, "README.md", {}, some)
        assert "**[API](api/README.md)**\n" in got and "- [B](api/b.md) -- B short\n" in got and "## Use" not in got, got
        assert got.index("(api/d.md)") < got.index("\n_Use_\n") < got.index("(api/b.md)") < got.index("\n_Lists_\n"), got
        for opening, about in (("One [thing](b.md) of\nROS 2.5 works. Then two.\n", " -- One thing of ROS 2.5 works.\n"),
                               ("<!-- BEGIN GENERATED x -->\nText.\n", "\n"), ("## Heading\nText.\n", "\n")):
            got = index({"form": "short"}, "README.md", {}, dict(some, **{"api/README.md": ({}, "# P\n\n" + opening)}))
            assert "**[API](api/README.md)**" + about in got, got
        assert kind_name("data/x/systemd-units.yaml") == "systemd unit" and kind_name("data/closed-libraries.yaml") == "closed library"
        assert "| `seen` | seen |" in words({"list": "known_by"}, page) and "| `seen` | Use it. |" in words(
            {"list": "known_by", "form": "may"}, page) and "| `owner-added` | owner added |" in words({"list": "origin"}, page)
        ref = {"id": "some-doc", "title": "Some document", "short": "Doc", "kind": "data-sheet", "publisher": "P",
               "url": "https://example.com/doc", "version": "1", "date_read": "2026-12-28"}
        refs = {REFERENCES: {"records": [ref]}}
        assert check_references(refs) == []
        errors = "\n".join(check_references({REFERENCES: {"records": [
            {"id": "x", "url": "example.com", "date_read": "2026-13-99", "how_used": "copied"}, ref, dict(ref, id="again")]}}))
        for expected in ("has the same url as 'some-doc'", "date_read must be", "url must start", "kind must be one of", "needs its terms"):
            assert expected in errors, (expected, errors)
        shown = show({"references": ["some-doc"]}, "references", page, {"some-doc": ref})
        assert shown == "[Doc](https://example.com/doc) ([entry](../overview/references.md#some-doc))", shown
        assert "[some-doc](../overview/references.md#some-doc) table 3" == show({"datasheet_place": "source:some-doc table 3"}, "datasheet_place", page)
        linked = "see [the sheet](../overview/references.md#some-doc) section 5.3, table 2."
        assert cited(linked, refs) == {"some-doc": ["section 5.3, table 2"]}, cited(linked, refs)
        for after_link, place in ((")\nsection 3.2 and more", "section 3.2"), (") sheet A2.", "sheet A2"), (") (topic 12).", "topic 12"),
                                  (' "a title") page 9.', "page 9"), (">) page 4", "page 4"), (") section\n  5", "section 5"),
                                  ("), pages 3, 4 and 7, which", "pages 3, 4 and 7"), (') section "Power input"', 'section "Power input"'),
                                  (") section 3, 4 servos", "section 3"), (") appendix B", "appendix B"),
                                  (") sections 2 and 3, and page 5", "sections 2 and 3, and page 5"), (") says", "")):
            got = cited("[d](%s../overview/references.md#some-doc%s" % ("<" if after_link[0] == ">" else "", after_link), refs)
            assert got == {"some-doc": [place] if place else []}, (after_link, got)
        odd = {"api/a.md": (dict(info("The <b> page"), description="Call /<robot>/walk -- `/<robot>`"), "")}
        got = index({"part": "api"}, "api/README.md", {}, odd) + index({"form": "short"}, "README.md", {}, odd) + llms_txt({}, odd)
        assert "[The &lt;b> page]" in got and "/&lt;robot>/walk -- `/<robot>`" in got and "/<robot>/walk" not in got, got
        assert "must be one line" in "\n".join(check_meta("api/a.md", dict(info("A"), description="One\n# Two")))
        grouped = index({"part": "api", "group": "Use"}, "api/README.md", {}, some)
        assert "[B]" in grouped and "[A]" not in grouped and "##" not in grouped, grouped
        assert "| `robot-on` | %s |" % FIND_BY["robot-on"][0] in words({"list": "find_by"}, page)
        got = a_to_z("overview/index.md", {"data/x.yaml": {"index": "name", "records": [{"id": "a", "name": "/a/<b>/c"}, {"id": "b", "name": "The <c>"}]}}, {})
        assert "**`/a/<b>/c`**" in got and "**The &lt;c>**" in got, got
        empty = block("table file=data/none.yaml columns=a")
        got = fill(page, empty + "\n" + empty + "\nServices:\n\n" + empty, {"data/none.yaml": {}}, {})
        assert got.count("_Not entered yet._") == 2 and "Services:\n\n" + empty.split("\n")[0] + "\n_Not" in got, got
        got = fill(page, "## A\n" + empty + "\n## B\n" + empty + "<details>\n<summary>S</summary>\n\n" + empty + "\n</details>\n",
                   {"data/none.yaml": {}}, {})
        assert got.count("_Not entered yet._") == 1 and got.index("## B") < got.index("_Not") < got.index("<details>"), got
        assert "'S' opens on nothing" in "\n".join(remarks_on(page, got)), remarks_on(page, got)
        things = {"data/t.yaml": {"index": "name", "records": [
            {"id": "a", "name": "/a/set_x", "page": page}, {"id": "b", "name": "/a/joy", "page": page}, {"id": "c", "name": "500"},
            {"id": "d", "name": "yes"}, {"id": "e", "name": "5V"}]}, "data/f.yaml": {"records": [{"id": "x", "interface": "/a/set_x"}]}}
        some = "table file=data/t.yaml columns=name"
        text_now = "# T\n" + block(some + " where=name:/a/joy") + block(some) + "## More\n" + block(some)
        got = fill("api/t.md", text_now, things, {})  # said once, and not where one record is chosen by its name
        assert got.count("not complete yet") == 1 and got.index("| 5V |") < got.index("not complete") < got.index("## More"), got
        both = {"api/t.md": ({"title": "List"}, "# List\n" + block(some)), page: ({"title": "Use"}, "# Use\n[`/a/joy`](#pad)\n## Show\n" + block(
            "table file=data/f.yaml columns=interface where=interface:/a/set_x") + "## Pad\n")}
        got = a_to_z("overview/index.md", things, both)
        for expected in ("[Use](../hardware/servos.md#show)", "[Use](../hardware/servos.md#pad)", "- **t 500** -- [List](../api/t.md)",
                         "- **t yes** -- [List]"):
            assert expected in got, (expected, got)
        assert got.index("### T") < got.index("### 0-9") < got.index("**5V**") and "| [0-9](#0-9)\n" in got, got
        assert "1 table cell(s)" in remarks_on(page, "| a | %s |\n| [b](%s) |\n" % ("x" * 301, "y" * 400))[0]
        assert "is the reference 'some-doc'" in "\n".join(check_page(page, "see <https://example.com/doc>", meta, {page}, refs))
        rests = {"about": "x", "fields": {"datasheet_place": {"type": "string", "meaning": "m"}}, "index": "nme", "records": [
            {"id": "a", "known_by": "part-datasheet", "evidence": "source:some-doc", "note": "see references.md#some-doc",
             "datasheet_place": "page 3"},
            {"id": "b", "known_by": "measured", "evidence": "pending: e", "datasheet_place": {
                "value": "source:some-doc page 3", "known_by": "inferred", "evidence": "pending: e", "reason": "references.md#some-doc"}},
            {"id": "c", "known_by": "measured", "evidence": "pending: e", "datasheet_place": {"unknown": "robot-on", "note": "references.md#x"}}]}
        errors = "\n".join(check_data("data/x.yaml", rests, {"some-doc"}))
        for expected in ("needs evidence 'source:<id> <place>'", "a: note must not link to a reference", "write the pointer",
                         "b.datasheet_place: reason must not link", "c.datasheet_place: note must not link",
                         "'index' must name the field"):
            assert expected in errors, (expected, errors)

        # A whole build on a small repository: it settles in one run, and each slip is caught.
        shown, sys.stdout = sys.stdout, open(os.devnull, "w")  # the builds below print their findings
        data["records"][0].update(known_by="maker-document", evidence=["source:some-doc page 7"], model="M-1")
        data["index"] = "model"
        put("data/servos.yaml", yaml.safe_dump(data, sort_keys=False))
        put("data/hazards.yaml", yaml.safe_dump({"about": "One hazard.", "fields": {
            k: {"type": "string", "meaning": "m", "must_be_known": True} for k in ("title", "do_not", "because", "instead", "severity")
        } | {"page": {"type": "string", "meaning": "m", "ref": "page"},
             "servo": {"type": "string", "meaning": "m", "ref": "data/servos.yaml#id"}}, "records": [
            {"id": "h1", "title": "T", "do_not": "Do not X.", "because": "Y happens.", "instead": "Do Z.",
             "severity": "critical", "page": page, "servo": "servo-9", "known_by": "measured", "evidence": ["pending: e"]}]}))
        put(REFERENCES, yaml.safe_dump({"about": "References.", "plain_list": True, "fields": {
            k: {"type": "string", "meaning": "m"} for k in ref if k != "id"}, "records": [ref, dict(ref, id="other-doc", url="https://example.com/2")]}))
        foot = "## References\n" + block("references")
        put(page, listed.replace("<details>", block("unknowns files=data/servos.yaml") + "<details>").replace("\n</details>\n", "\n</details>\n\n" + foot).replace(
            "# T\n", "# T\n" + block("hazards page=" + page)))
        put("AGENTS.md", "# Agents\n" + block("hazards severity=critical") + block("index form=table") + block("paste-block"))
        others = ("CONTRIBUTING.md", "NOTICE.md", "SECURITY.md")
        for name in others:
            put(name, "# Text\n")
        put("README.md", "# R\n[agents](AGENTS.md)\n" + "".join("[x](%s)\n" % name for name in others) + block("hazards form=short") + block("progress") + block("index form=short"))
        for part in PARTS:
            put(part + "/README.md", "# P\n" + block("index part=" + part))
        head = "<!--\ntitle: %s\ndescription: %s\npart: %s\nstatus: draft\n-->\n# %s\n"
        put("overview/index.md", head % ("Index", "Names", "overview", "Index") + block("a-to-z") + foot)
        put("overview/hazards.md", head % ("Hazards", "Every hazard", "overview", "Hazards") + block("hazards") + foot)
        put("overview/open-questions.md", head % ("Open", "What is open", "overview", "Open") + foot)
        put("overview/references.md", head % ("References", "Documents", "overview", "References") + block("reference-list"))
        assert build(False) == 0
        before = {path: read(path) for path in walk()}
        assert build(True) == 0 and build(False) == 0 and before == {path: read(path) for path in walk()}
        assert "[full text](hardware/servos.md)" in read("README.md") and "0 of the 1 pages" in read("README.md")
        assert "- **M-1** -- servo, [T](../hardware/servos.md)" in read("overview/index.md"), read("overview/index.md")
        assert "([details](../overview/references.md#some-doc)): page 7" in read(page), read(page)
        assert "- **Cited by:** [T](../hardware/servos.md)" in read("overview/references.md")
        for name in (page, "overview/references.md", "overview/open-questions.md"):  # every page ends with the notice
            assert read(name).endswith("; see the [notice](../NOTICE.md).\n<!-- END GENERATED -->\n"), read(name)

        def after(path, new):
            """The result of --check with one file changed."""
            old = read(path)
            put(path, new)
            result = build(True)
            put(path, old)
            return result
        assert after("README.md", read("README.md").replace("index form=short", "index form=table")) == 1  # an index is gone
        assert after("AGENTS.md", "# Agents\n" + block("paste-block")) == 1
        assert after(page, read(page).split("## References")[0]) == 1
        assert after("README.md", read("README.md").replace("[agents](AGENTS.md)", "")) == 1
        assert after("README.md", read("README.md").replace("<!-- BEGIN GENERATED index", "```\n<!-- BEGIN GENERATED index") + "```\n") == 1
        assert after(page, read(page).replace("## References\n", "")) == 1
        assert after("AGENTS.md", read("AGENTS.md") + "See `overview/dangers.md`.\n") == 1
        for stray in ("guides/zebra.md", "api/zoo/README.md"):  # a page that no index lists
            put(stray, "# Zebra\nText.\n")
            assert build(True) == 1, stray
            os.remove(os.path.join(ROOT, stray))
        servos = read("data/servos.yaml")
        put(page, read(page).replace("columns=servo_id,origin", "columns=servo_id,origin where=servo_id:1"))
        assert build(False) == 1  # servo-2 is now in no table
        put(page, read(page).replace(" where=servo_id:1", ""))
        assert build(False) == 0 and servos == read("data/servos.yaml")
        put("data/lost.yaml", "about: Nothing shows this.\nfields: {}\nrecords: []\n")
        assert build(False) == 1  # a data file that no block shows
        os.remove(os.path.join(ROOT, "data/lost.yaml"))
        put("api/new.md", head % ("New page", "\"What is new -- details\"", "api", "New page") + "[d](../overview/references.md#other-doc) page 9\n" + foot)
        assert build(True) == 1 and build(False) == 0
        assert "[New page](api/new.md) -- What is new\n" in read("README.md") and "-- What is new -- details" in read("api/README.md")
        assert "| `api/new.md` | What is new |" in read("AGENTS.md") and "[New page](api/new.md)" in read("llms.txt")
        assert "#other-doc)): page 9" in read("api/new.md") and "[New page](../api/new.md)" in read("overview/references.md")
        assert after("api/new.md", read("api/new.md").replace("#other-doc) page", "#no-doc) page")) == 1  # a wrong id
        put("api/new.md", read("api/new.md").replace("[d](../overview/references.md#other-doc) page 9", "[d](../overview/references.md#some-doc)"))
        assert build(False) == 0 and "other-doc" not in read("api/new.md") and "#some-doc))\n" in read("api/new.md")
        os.remove(os.path.join(ROOT, "api/new.md"))
        assert build(False) == 0 and "new.md" not in read("README.md") + read("AGENTS.md") + read("llms.txt")
        assert ("- HAZARD: Do not X. Full text: %s/blob/main/hardware/servos.md\n" % SPEC_URL in read("AGENTS.md")
                and "Y happens." not in read("AGENTS.md").split("```markdown")[1])  # the text to paste holds the short form
        assert "HAZARD (critical): Do not X." in read("llms.txt") and "HAZARD:" in read(page)
        good = read(page)
        put(page, good.replace("| 1 | off the shelf |", "| 1 | edited by hand |"))
        assert build(True) == 1
        put(page, good.replace("<!-- END GENERATED -->\n## Open", "## Open", 1))
        broken_page = read(page)
        assert build(False) == 1 and read(page) == broken_page  # nothing is deleted when a marker is missing
        put(page, good.replace(block("hazards page=" + page).split("\n")[0], "<!-- BEGIN GENERATED hazards severity=caution -->"))
        assert build(True) == 1  # the hazard is no longer shown on its own page
        put(page, good)
        hazard_file = read("data/hazards.yaml")
        put("data/hazards.yaml", hazard_file.replace("severity: critical", "severity: n/a"))
        assert build(True) == 1  # a hazard cannot drop out of the critical list
        put("data/servos.yaml", read("data/servos.yaml") + "complete: true\n")
        put("data/hazards.yaml", hazard_file)
        assert build(True) == 1  # servo-9 does not exist, and the servo list now says it is complete
        sys.stdout.close()
        sys.stdout = shown
    ROOT = keep
    print("self-test ok")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"], ["--self-test"]):
        sys.exit(__doc__)
    sys.exit(self_test() if sys.argv[1:] == ["--self-test"] else build(check=sys.argv[1:] == ["--check"]))
