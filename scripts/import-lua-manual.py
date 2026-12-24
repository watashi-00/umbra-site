#!/usr/bin/env python3
"""Convert the Lua reference manual source (manual.of) to Umbra docs markdown.

Usage: python3 scripts/import-lua-manual.py /path/to/manual.of

The manual is copyright Lua.org, PUC-Rio, under the MIT license. Umbra
currently ships stock Lua 5.5.1 semantics, so the reference text is carried
over with attribution and only distribution-level edits.
"""
import re
import sys
from pathlib import Path

CHAPTER_SLUGS = [
    "introduction",
    "basic-concepts",
    "the-language",
    "c-api",
    "auxiliary-library",
    "standard-libraries",
    "lua-standalone",
    "incompatibilities",
    "complete-syntax",
]

NO_ARG = {
    "nil": "`nil`",
    "false": "`false`",
    "true": "`true`",
    "Cdots": "`...`",
    "ldots": "…",
    "pi": "π",
    "VerBar": "|",
    "Open": "{",
    "Close": "}",
    "ANSI": "ANSI",
    "At": "@",
    "leq": "≤",
    "En": "–",
    "Or": "|",
    "OrNL": "\n|",
    "fail": "**fail**",
    "rep": "",
}

CODE_MACROS = {"id", "Lid", "defid", "T", "Rw", "rw", "St", "Char", "num", "idx"}
ITALIC_MACROS = {"emph", "emphx", "x", "N"}
DROP_MACROS = {"C", "Ci", "index", "apii"}


def balanced(text, start):
    """start points at '{'; return (inner, index after matching '}')."""
    depth = 0
    i = start
    while i < len(text):
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:i], i + 1
        i += 1
    raise ValueError("unbalanced braces")


def split_top(text, sep="|"):
    depth = 0
    for i, ch in enumerate(text):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        elif ch == sep and depth == 0:
            return text[:i], text[i + 1:]
    return text, None


def slugify(text):
    text = re.sub(r"[^a-z0-9 _-]", "", text.lower())
    return text.replace(" ", "-").strip("-") or "section"


class Converter:
    def __init__(self, labels):
        self.labels = labels  # label -> (chapter_slug, anchor)
        self.code_blocks = []

    def fence(self, body, lang="lua"):
        token = f"\x00CODE{len(self.code_blocks)}\x00"
        self.code_blocks.append(f"```{lang}\n{body.strip()}\n```")
        return f"\n\n{token}\n\n"

    def link_for(self, label, text=None):
        label = label.strip()
        target = self.labels.get(label)
        shown = text or label
        if target:
            slug, anchor = target
            return f"[{shown}](/docs/{slug}/#{anchor})" if anchor else f"[{shown}](/docs/{slug}/)"
        return shown

    def convert(self, text):
        out = []
        i = 0
        while i < len(text):
            ch = text[i]
            if ch == "@":
                m = re.match(r"@([A-Za-z][A-Za-z0-9]*)", text[i:])
                if not m:
                    out.append("@")
                    i += 1
                    continue
                name = m.group(1)
                j = i + m.end()
                if j < len(text) and text[j] == "{":
                    inner, j = balanced(text, j)
                    out.append(self.macro(name, inner))
                elif name in NO_ARG:
                    out.append(NO_ARG[name])
                else:
                    out.append(f"@{name}")
                i = j
            elif ch == "{":
                inner, j = balanced(text, i)
                out.append(self.convert(inner))
                i = j
            elif ch == "}":
                i += 1
            else:
                out.append(ch)
                i += 1
        return "".join(out)

    def macro(self, name, inner):
        if name in DROP_MACROS:
            return ""
        if name in ("sect1", "sect2", "sect3", "sect4"):
            level = {"sect1": 1, "sect2": 2, "sect3": 3, "sect4": 4}[name]
            label, body = split_top(inner)
            if body is None:
                body = label
            title = ""
            tm = re.search(r"@title\{", body)
            if tm:
                tinner, tend = balanced(body, tm.end() - 1)
                title = self.convert(tinner).strip()
                body = body[:tm.start()] + body[tend:]
            heading = "#" * level + " " + title + "\n\n" if title else ""
            return "\n\n" + heading + self.convert(body) + "\n\n"
        if name in ("simplesect", "manual"):
            return self.convert(inner)
        if name == "title":
            return self.convert(inner)
        if name in ("APIEntry", "LibEntry"):
            sig, body = split_top(inner)
            sig = " ".join(sig.split())
            sig = re.sub(r"@rep\{([^}]*)\}", r"<\1>", sig)
            sig = sig.replace("@ldots", "...").replace("@Cdots", "...")
            return f"\n\n### `{sig}`\n\n" + self.convert(body or "") + "\n\n"
        if name in ("description", "itemize"):
            return "\n\n" + self.convert(inner) + "\n\n"
        if name == "item":
            term, body = split_top(inner)
            if body is None:
                return "\n- " + self.inline(term) + "\n"
            return f"\n- **{self.inline(term)}**: " + self.inline(body) + "\n"
        if name == "verbatim":
            body = re.sub(r"@rep\{([^}]*)\}", r"<\1>", inner)
            body = body.replace("@Cdots", "...").replace("@ldots", "...")
            body = body.replace("@OrNL", "|").replace("@Or", "|").replace("@fail", "fail")
            return self.fence(body)
        if name == "Produc":
            body = self.convert(inner).strip()
            body = re.sub(r"\s*\n\s*", "\n", body)
            return self.fence(body, lang="")
        if name == "producname":
            return self.convert(inner).strip() + " ::= "
        if name == "producbody":
            return self.convert(inner).strip()
        if name == "bnfter":
            return "`" + self.convert(inner).strip() + "`"
        if name == "bnfNter":
            return "*" + self.convert(inner).strip() + "*"
        if name == "bnfopt":
            return "[ " + self.convert(inner).strip() + " ]"
        if name == "bnfrep":
            return "{ " + self.convert(inner).strip() + " }"
        if name == "Or":
            return " | "
        if name == "OrNL":
            return "\n| "
        if name in CODE_MACROS:
            body = self.convert(inner).strip().replace("`", "'")
            return f"`{body}`"
        if name in ITALIC_MACROS:
            return "*" + self.inline(inner) + "*"
        if name == "def":
            return "**" + self.inline(inner) + "**"
        if name == "Q":
            return "“" + self.inline(inner) + "”"
        if name == "M":
            return "*" + self.inline(inner) + "*"
        if name == "sp":
            return "^" + self.inline(inner)
        if name in ("see", "See", "seeC", "refsec"):
            label = inner.strip()
            return "(see " + self.link_for(label, f"§{label}") + ")"
        if name == "seeF":
            label = inner.strip()
            return "(see " + self.link_for(label, f"`{label}`") + ")"
        if name == "link":
            label, body = split_top(inner)
            return self.link_for(label, self.inline(body or label))
        if name == "fail":
            return "**fail**"
        if name == "rep":
            return "<" + self.inline(inner) + ">"
        if name in NO_ARG:
            return NO_ARG[name]
        return self.convert(inner)

    def inline(self, text):
        return " ".join(self.convert(text).split())

    def finish(self, md):
        # Collapse soft line wraps outside fenced blocks (kept as tokens).
        parts = re.split(r"\n\s*\n", md)
        cleaned = []
        for part in parts:
            part = part.strip()
            if not part:
                continue
            if part.startswith("#") or part.startswith("\x00CODE"):
                cleaned.append(part)
            elif part.startswith("- "):
                lines = [ln.strip() for ln in part.splitlines() if ln.strip()]
                items = []
                for ln in lines:
                    if ln.startswith("- ") or not items:
                        items.append(ln)
                    else:
                        items[-1] += " " + ln
                cleaned.append("\n".join(items))
            else:
                cleaned.append(" ".join(part.split()))
        md = "\n\n".join(cleaned)
        for idx, block in enumerate(self.code_blocks):
            md = md.replace(f"\x00CODE{idx}\x00", block)
        return md.strip() + "\n"


def top_level_sections(text, macro):
    sections = []
    i = 0
    needle = "@" + macro + "{"
    while True:
        start = text.find(needle, i)
        if start < 0:
            return sections
        inner, end = balanced(text, start + len(needle) - 1)
        sections.append(inner)
        i = end


def section_title(inner):
    tm = re.search(r"@title\{", inner)
    if not tm:
        return ""
    tinner, _ = balanced(inner, tm.end() - 1)
    plain = re.sub(r"@\w+\{([^}]*)\}", r"\1", tinner)
    return " ".join(plain.split())


def collect_labels(chapters):
    labels = {}
    for idx, inner in enumerate(chapters):
        slug = CHAPTER_SLUGS[idx]
        head = inner.split("@title")[0]
        if "|" in head:
            labels[head.split("|")[0].strip()] = (slug, "")
        for m in re.finditer(r"@(sect[1-4])\{([^|{}]*)\|", inner):
            label = m.group(2).strip()
            if not label:
                continue
            # anchor from the following @title
            tm = re.search(r"@title\{", inner[m.end():m.end() + 200])
            anchor = slugify(section_title(inner[m.start():])) if tm else slugify(label)
            labels[label] = (slug, anchor)
        for m in re.finditer(r"@(?:APIEntry|LibEntry)\{\s*([^|]+)\|", inner):
            sig = " ".join(m.group(1).split()).replace("@Cdots", "...").replace("@ldots", "...")
            name_m = re.search(r"(luaL?_[A-Za-z0-9_]+)", sig)
            if name_m:
                labels[name_m.group(1)] = (slug, slugify(sig))
            else:
                name = sig.split("(")[0].strip()
                if name:
                    labels[name] = (slug, slugify(sig))
    return labels


def main():
    src = Path(sys.argv[1]).read_text(encoding="utf-8")
    manual_start = src.index("@manual{")
    manual, _ = balanced(src, manual_start + len("@manual"))
    chapters = top_level_sections(manual, "sect1")
    assert len(chapters) == len(CHAPTER_SLUGS), len(chapters)
    labels = collect_labels(chapters)
    out_dir = Path(__file__).resolve().parent.parent / "src/content/docs"
    out_dir.mkdir(parents=True, exist_ok=True)
    for idx, inner in enumerate(chapters):
        conv = Converter(labels)
        title = section_title(inner)
        md = conv.finish(conv.convert(inner))
        # Drop the chapter H1; the docs layout renders the title.
        md = re.sub(r"^# .*\n\n", "", md)
        if md.startswith(title + "\n\n"):
            md = md[len(title) + 2:]
        md = re.sub(r"^[^\n]*\|\s*" + re.escape(title) + r"\n\n", "", md)
        md = md.replace("(see (see ", "(see ")
        first = next((p for p in md.split("\n\n") if p and not p.startswith("#")), "")
        desc = re.sub(r"\[([^]]*)\]\([^)]*\)", r"\1", first)
        desc = re.sub(r"[*`]", "", desc)
        desc = desc[:180].rsplit(" ", 1)[0].strip()
        front = (
            "---\n"
            f'title: "{idx + 1}. {title}"\n'
            f'description: "{desc}"\n'
            f"order: {idx + 1}\n"
            "---\n\n"
        )
        path = out_dir / f"{CHAPTER_SLUGS[idx]}.md"
        path.write_text(front + md, encoding="utf-8")
        print(path.name, len(md.split()), "words")


if __name__ == "__main__":
    main()
