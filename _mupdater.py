import sys, re
from pathlib import Path

# usage: _mupdater.py <file> [cursor line (1-based)]
# 커서가 있는 씬 클래스의 construct 안에서만 self.embed()를 지우고,
# 그 construct의 마지막 ## 바로 위에 다시 넣는다. 다른 클래스는 건드리지 않음.
# 줄 번호가 없으면 파일의 마지막 씬 클래스를 대상으로 한다.


def _scene_classes(lines):
    class_pat = re.compile(r"^class\s+\w+\s*\(([^)]*)\)\s*:")
    def_pat = re.compile(r"^(\s+)def\s+construct\s*\(")
    classes = []  # (class_start, class_end, construct_start, construct_end)

    i = 0
    while i < len(lines):
        m = class_pat.match(lines[i])
        if not (m and ("InteractiveScene" in m.group(1) or "Scene2D" in m.group(1))):
            i += 1
            continue
        cls_start, c_start, c_end = i, -1, -1
        i += 1
        while i < len(lines):
            line = lines[i]
            stripped = line.lstrip()
            if stripped == "" or stripped.startswith("#"):
                i += 1
                continue
            if not line.startswith((" ", "\t")):
                break
            dm = def_pat.match(line)
            if dm:
                method_indent = dm.group(1)
                start = i + 1
                end = len(lines)
                j = start
                while j < len(lines):
                    l2 = lines[j]
                    s2 = l2.lstrip()
                    if s2 == "" or s2.startswith("#"):
                        j += 1
                        continue
                    if len(l2) - len(s2) <= len(method_indent):
                        end = j
                        break
                    j += 1
                c_start, c_end = start, end
                i = j
                continue
            i += 1
        classes.append((cls_start, i, c_start, c_end))
    return classes


def _update(path_str, cursor=None):
    path = Path(path_str)
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)

    classes = _scene_classes(lines)
    if cursor is None:
        target = classes[-1] if classes else None
    else:
        target = next((c for c in classes if c[0] <= cursor < c[1]), None)
    if target is None or target[2] < 0:
        return
    _, _, start, end = target

    body = [l for l in lines[start:end] if l.strip() != "self.embed()"]
    hash_idx = next((k for k in range(len(body) - 1, -1, -1) if body[k].strip().startswith("##")), None)
    if hash_idx is not None:
        hl = body[hash_idx]
        indent = hl[: len(hl) - len(hl.lstrip())]
        body.insert(hash_idx, f"{indent}self.embed()\n")

    out = "".join(lines[:start] + body + lines[end:])
    if out != text:
        path.write_text(out, encoding="utf-8")


_f = next((a for a in sys.argv[1:] if a.endswith(".py")), None)
_n = next((int(a) - 1 for a in sys.argv[1:] if a.isdigit()), None)
if _f:
    _update(_f, _n)
