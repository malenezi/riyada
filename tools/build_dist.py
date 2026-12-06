#!/usr/bin/env python3
"""Package the skills as zips for Claude apps and for founders who do not use git.

    python tools/build_dist.py            # writes dist/
    python tools/build_dist.py --check    # rebuilds, then verifies every archive

Writes:
    dist/<skill>.zip        one top-level folder named after the skill, for upload
                            as a custom skill
    dist/riyada-<version>.zip  every skill plus templates, context, workflows,
                            frameworks, examples, evaluations and docs, for
                            founders who want everything in one download
    dist/SHA256SUMS         checksums for every archive

--check verifies that each skill archive holds exactly one skill folder with a
SKILL.md whose name matches, that every bundled Python script compiles, that no
cache or hidden files slipped in, and that the checksums match.

Exit status: 0 built (and verified), 1 verification failed.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FULL = ["README.md", "README.ar.md", "LICENSE", "CHANGELOG.md", "ROADMAP.md", "registry.json",
        "skills", "templates", "context", "workflows", "frameworks", "examples", "evaluations",
        "docs", "shared", "tools"]
SKIP_PARTS = {"__pycache__", ".git", "dist", ".DS_Store"}


def version() -> str:
    return json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]


def files_under(path: Path):
    if path.is_file():
        yield path
        return
    for f in sorted(path.rglob("*")):
        if f.is_file() and not (set(f.relative_to(ROOT).parts) & SKIP_PARTS) and not f.name.startswith("."):
            yield f


def write_zip(out: Path, entries):
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for src, arc in entries:
            info = zipfile.ZipInfo(str(arc).replace("\\", "/"), date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, src.read_bytes())


def build() -> list:
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    for old in dist.glob("*.zip"):
        old.unlink()
    made = []
    for skill in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
        out = dist / f"{skill.name}.zip"
        write_zip(out, [(f, Path(skill.name) / f.relative_to(skill)) for f in files_under(skill)])
        made.append(out)
    full = dist / f"riyada-{version()}.zip"
    entries = []
    for name in FULL:
        p = ROOT / name
        if p.exists():
            entries += [(f, Path(f"riyada-{version()}") / f.relative_to(ROOT)) for f in files_under(p)]
    write_zip(full, entries)
    made.append(full)
    sums = "".join(f"{hashlib.sha256(m.read_bytes()).hexdigest()}  {m.name}\n" for m in made)
    (dist / "SHA256SUMS").write_text(sums, encoding="utf-8")
    for m in made:
        print(f"wrote {m.relative_to(ROOT)}")
    return made


def verify(made: list) -> list:
    problems = []
    sums = dict(reversed(line.split("  ", 1)) for line in
                (ROOT / "dist/SHA256SUMS").read_text(encoding="utf-8").splitlines() if line)
    for m in made:
        if sums.get(m.name) != hashlib.sha256(m.read_bytes()).hexdigest():
            problems.append(f"{m.name}: checksum mismatch")
        with zipfile.ZipFile(m) as z:
            names = z.namelist()
            if z.testzip() is not None:
                problems.append(f"{m.name}: corrupt member")
            bad = [n for n in names if "__pycache__" in n or "/." in n]
            if bad:
                problems.append(f"{m.name}: unwanted files: {bad[:3]}")
            for n in names:
                if n.endswith(".py"):
                    try:
                        compile(z.read(n).decode("utf-8"), n, "exec")
                    except SyntaxError as e:
                        problems.append(f"{m.name}: {n} does not compile: {e}")
            if m.name.startswith("riyada-"):
                continue
            tops = {n.split("/", 1)[0] for n in names}
            skill = m.stem
            if tops != {skill}:
                problems.append(f"{m.name}: expected one top-level folder '{skill}', found {sorted(tops)}")
            if f"{skill}/SKILL.md" not in names:
                problems.append(f"{m.name}: no SKILL.md")
                continue
            head = z.read(f"{skill}/SKILL.md").decode("utf-8")
            mm = re.search(r"^name:\s*(\S+)", head, re.M)
            if not mm or mm.group(1) != skill:
                problems.append(f"{m.name}: SKILL.md name does not match the folder")
            for ref in set(re.findall(r"`((?:assets|references|scripts)/[A-Za-z0-9_.\-/]+)`", head)):
                if not any(n == f"{skill}/{ref}" or n.startswith(f"{skill}/{ref}") for n in names):
                    problems.append(f"{m.name}: SKILL.md mentions {ref}, which is not in the archive")
    return problems


def main() -> int:
    made = build()
    if "--check" in sys.argv[1:]:
        problems = verify(made)
        if problems:
            print("\n".join(problems))
            return 1
        print(f"verified {len(made)} archives")
    return 0


if __name__ == "__main__":
    sys.exit(main())
