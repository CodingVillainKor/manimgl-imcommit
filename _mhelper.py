import sys, re, pyperclip

try:
    checkpoint_paste
except NameError:
    raise SystemExit  # not in manimgl session

_f = next((a for a in sys.argv if a.endswith(".py")), None)
if not _f:
    raise SystemExit

with open(_f, encoding="utf-8") as _fh:
    _lines = _fh.readlines()

# Keep this file ASCII-only: the Ctrl+Q keybinding reads it with open() (cp949 on Windows).
# Running scene class: `self` of the embed session, else the class arg given to manimgl.
try:
    _cls = type(self).__name__
except NameError:
    _rest = sys.argv[sys.argv.index(_f) + 1:]
    _cls = next((a for a in _rest if not a.startswith("-")), None)

# Class range: from the "class <name>" line up to the next unindented line.
_start, _end = 0, len(_lines)
if _cls:
    _pat = re.compile(rf"^class\s+{re.escape(_cls)}\s*[(:]")
    _start = next((i for i, l in enumerate(_lines) if _pat.match(l)), None)
    if _start is None:
        print(f"class '{_cls}' not found in {_f}")
        raise SystemExit
    for _j in range(_start + 1, len(_lines)):
        _l = _lines[_j]
        if _l.strip() and not _l.startswith((" ", "\t", "#")):
            _end = _j
            break

for _i in range(_end - 1, _start - 1, -1):
    if _lines[_i].strip().startswith("##"):
        pyperclip.copy("".join(_lines[_i:_end]).rstrip() + "\n")
        break
else:
    print(f"no '##' cell in {_cls}")
    raise SystemExit

checkpoint_paste()
