"""Extract, merge and compile translations without GNU gettext.

    python scripts/i18n.py          # update locale/en/.../django.po and compile .mo
    python scripts/i18n.py --check  # fail if any string is untranslated or .mo is stale

Source strings are written in Portuguese ({% translate "…" %} in templates,
_("…") / gettext_lazy("…") in Python). English lives in the .po file.
"""

import re
import sys
from pathlib import Path

import polib

ROOT = Path(__file__).resolve().parent.parent
PO_PATH = ROOT / "locale" / "en" / "LC_MESSAGES" / "django.po"
MO_PATH = PO_PATH.with_suffix(".mo")

TEMPLATE_RE = re.compile(r"""\{%\s*translate\s+"((?:[^"\\]|\\.)*)"(?:\s+as\s+\w+)?\s*%\}""")
PYTHON_RE = re.compile(r"""\b_\(\s*"((?:[^"\\]|\\.)*)"\s*\)""")
SOURCES = [
    ("portfolio", "*.html", TEMPLATE_RE),
    ("templates", "*.html", TEMPLATE_RE),
    ("portfolio", "*.py", PYTHON_RE),
    ("diano_portfolio", "*.py", PYTHON_RE),
]


def extract() -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for folder, pattern, regex in SOURCES:
        for path in sorted((ROOT / folder).rglob(pattern)):
            if "migrations" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            for match in regex.finditer(text):
                line = text.count("\n", 0, match.start()) + 1
                found.setdefault(match.group(1), []).append(f"{path.relative_to(ROOT)}:{line}")
    return found


def main(check: bool) -> int:
    strings = extract()
    po = polib.pofile(str(PO_PATH)) if PO_PATH.exists() else polib.POFile()
    po.metadata = {
        "Project-Id-Version": "portfolio",
        "Language": "en",
        "MIME-Version": "1.0",
        "Content-Type": "text/plain; charset=UTF-8",
        "Content-Transfer-Encoding": "8bit",
        "Plural-Forms": "nplurals=2; plural=(n != 1);",
    }
    existing = {entry.msgid: entry for entry in po}
    merged = polib.POFile()
    merged.metadata = po.metadata
    for msgid, occurrences in sorted(strings.items()):
        entry = existing.get(msgid) or polib.POEntry(msgid=msgid, msgstr="")
        entry.occurrences = [tuple(o.rsplit(":", 1)) for o in occurrences]
        entry.obsolete = False
        merged.append(entry)

    missing = [e.msgid for e in merged if not e.msgstr]
    if check:
        # Compare compiled catalogues by content: file dates do not survive a git checkout.
        compiled = {e.msgid: e.msgstr for e in polib.pofile(str(PO_PATH)) if e.msgstr}
        shipped = {e.msgid: e.msgstr for e in polib.mofile(str(MO_PATH))} if MO_PATH.exists() else {}
        stale = compiled != {k: v for k, v in shipped.items() if k}
        extra = set(strings) - set(existing)
        problems = [f"untranslated: {m}" for m in missing] + [f"not in .po: {m}" for m in sorted(extra)]
        if stale:
            problems.append(".mo does not match .po — run scripts/i18n.py")
        for problem in problems:
            print(problem)
        return 1 if problems else 0

    merged.save(str(PO_PATH))
    merged.save_as_mofile(str(MO_PATH))
    print(f"{len(merged)} strings, {len(missing)} untranslated")
    for m in missing:
        print("  -", m)
    return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv))
