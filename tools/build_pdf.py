"""Print CHECKLIST.md to "Roof Mapping Mission Checklist.pdf" with headless Chrome or Edge.

Usage (from the repo folder):  python tools\\build_pdf.py
Handles only the Markdown that CHECKLIST.md uses.
"""
import html
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "CHECKLIST.md")
OUT = os.path.join(ROOT, "Roof Mapping Mission Checklist.pdf")


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return t


def render_list(lines):
    items = []
    for ln in lines:
        if not ln.strip():
            continue
        m = re.match(r"^- (\[ \] )?(.*)", ln)
        if m:
            items.append({"check": bool(m.group(1)), "text": m.group(2), "parts": []})
            continue
        it = items[-1]
        if re.match(r"^ {6}", ln):
            it["parts"].append(("code", ln[6:]))
        elif re.match(r"^  - ", ln):
            it["parts"].append(("sub", ln[4:]))
        else:
            it["parts"].append(("p", ln.strip()))
    out = ['<ul class="checks">' if any(i["check"] for i in items) else "<ul>"]
    for it in items:
        cls = ' class="box"' if it["check"] else ""
        out.append(f"<li{cls}>{inline(it['text'])}")
        prev = None
        for kind, txt in it["parts"]:
            if kind != prev and prev in ("sub", "code"):
                out.append("</ul>" if prev == "sub" else "</pre>")
            if kind == "sub":
                if prev != "sub":
                    out.append("<ul>")
                out.append(f"<li>{inline(txt)}</li>")
            elif kind == "code":
                out.append(("<pre>" if prev != "code" else "\n") + html.escape(txt))
            else:
                out.append(f"<p>{inline(txt)}</p>")
            prev = kind
        if prev in ("sub", "code"):
            out.append("</ul>" if prev == "sub" else "</pre>")
        out.append("</li>")
    out.append("</ul>")
    return "".join(out)


def render(md):
    lines = md.splitlines()
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
        elif ln.startswith("# "):
            out.append(f"<h1>{inline(ln[2:])}</h1>"); i += 1
        elif ln.startswith("## "):
            out.append(f"<h2>{inline(ln[3:])}</h2>"); i += 1
        elif ln.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i].lstrip("> ").strip()); i += 1
            out.append(f'<div class="note">{inline(" ".join(buf))}</div>')
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r"-+", c) for c in cells):
                    rows.append(cells)
                i += 1
            t = ["<table>"] + [f"<tr><th>{inline(r[0])}</th><td>{inline(r[1])}</td></tr>" for r in rows[1:]] + ["</table>"]
            out.append("".join(t))
        elif ln.startswith("- "):
            buf = []
            while i < len(lines):
                cur = lines[i]
                if cur.strip() == "":
                    nxt = next((l for l in lines[i + 1:] if l.strip()), "")
                    if not (nxt.startswith("  ") or nxt.startswith("- ")):
                        break
                elif not (cur.startswith("- ") or cur.startswith("  ")):
                    break
                buf.append(cur); i += 1
            out.append(render_list(buf))
        else:
            buf = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "- ", ">", "|")):
                buf.append(lines[i].strip()); i += 1
            out.append("<p>" + "<br>".join(inline(b) for b in buf) + "</p>")
    return "\n".join(out)


CSS = """
@page { size: Letter; margin: 0.6in 0.65in 0.7in; }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; line-height: 1.42; color: #1b1b1f; }
h1 { font-size: 22pt; margin: 0 0 4pt; letter-spacing: -0.2pt; }
h2 { font-size: 13.5pt; margin: 16pt 0 6pt; padding-bottom: 3pt; border-bottom: 2px solid #4FA37C; break-after: avoid; }
p { margin: 4pt 0; }
code, pre { font-family: Consolas, monospace; font-size: 9.5pt; }
code { background: #eef1ee; padding: 0 3px; border-radius: 3px; }
pre { background: #eef1ee; padding: 6pt 8pt; border-radius: 4px; margin: 4pt 0; white-space: pre-wrap; }
ul { margin: 3pt 0; padding-left: 16pt; }
ul.checks { list-style: none; padding-left: 0; }
ul.checks > li { position: relative; padding-left: 20pt; margin: 4pt 0; break-inside: avoid; }
ul.checks > li.box::before { content: ""; position: absolute; left: 0; top: 2.5pt; width: 10pt; height: 10pt;
  border: 1.4px solid #1b1b1f; border-radius: 2px; }
ul.checks > li ul { padding-left: 14pt; }
ul.checks > li ul li { margin: 1pt 0; }
.note { background: #f2f0ea; border-left: 4px solid #4FA37C; padding: 6pt 9pt; margin: 8pt 0; break-inside: avoid; }
table { border-collapse: collapse; margin: 6pt 0; break-inside: avoid; }
th, td { text-align: left; padding: 3pt 10pt 3pt 0; border-bottom: 1px solid #d8d8d8; vertical-align: top; }
th { font-weight: 600; white-space: nowrap; }
"""


def find_browser():
    cands = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    for c in cands:
        if os.path.exists(c):
            return c
    sys.exit("Chrome or Edge not found. Open CHECKLIST.md on GitHub and print it from there instead.")


def main():
    with open(SRC, encoding="utf-8") as f:
        body = render(f.read())
    page = f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>Roof Mapping Mission Checklist</title><style>{CSS}</style></head><body>{body}</body></html>'
    tmp = tempfile.mkdtemp()
    src = os.path.join(tmp, "checklist.html")
    with open(src, "w", encoding="utf-8") as f:
        f.write(page)
    subprocess.run([find_browser(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--user-data-dir={os.path.join(tmp, 'profile')}", f"--print-to-pdf={OUT}",
                    "file:///" + src.replace("\\", "/")], check=True, capture_output=True)
    print("Wrote", OUT)


if __name__ == "__main__":
    main()
