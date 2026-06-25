"""Render PROJECT_REPORT.md as a styled, self-contained HTML document."""

from __future__ import annotations

import html
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "PROJECT_REPORT.md"
TARGET = ROOT / "PROJECT_REPORT_PRINT.html"


CSS = r"""
@page {
  size: A4;
  margin: 16mm 15mm 18mm;
  @bottom-center {
    content: "AI-Based Intelligent Online Proctoring System  •  Page " counter(page);
    color: #64748b;
    font: 8.5pt "Segoe UI", Arial, sans-serif;
  }
}
* { box-sizing: border-box; }
html { background: #eef2f7; }
body {
  width: 180mm;
  margin: 0 auto;
  padding: 0;
  background: #fff;
  color: #1e293b;
  font: 10.4pt/1.58 Georgia, "Times New Roman", serif;
  letter-spacing: .005em;
}
h1, h2, h3, h4 {
  color: #0f3557;
  font-family: "Segoe UI", Arial, sans-serif;
  line-height: 1.22;
  break-after: avoid-page;
}
h1 {
  margin: 0 0 6mm;
  padding-bottom: 2.5mm;
  border-bottom: 2px solid #16a3a3;
  font-size: 22pt;
}
h1.title {
  margin: 13mm 0 5mm;
  padding: 7mm 5mm 5mm;
  border: 0;
  border-top: 5px solid #16a3a3;
  border-bottom: 1px solid #b8c8d8;
  color: #092f4f;
  font-size: 27pt;
  text-align: center;
  letter-spacing: .01em;
}
h1.chapter { break-before: page; }
h2 {
  margin: 7mm 0 3mm;
  color: #13547a;
  font-size: 16pt;
}
h2.subtitle {
  margin: 0 0 7mm;
  color: #36738f;
  font-size: 16pt;
  font-weight: 500;
  text-align: center;
}
h2.section-start { break-before: page; }
h3 { margin: 5mm 0 2mm; font-size: 12.5pt; }
h4 { margin: 4mm 0 1.5mm; font-size: 11pt; }
p { margin: 0 0 3.2mm; text-align: justify; orphans: 3; widows: 3; }
strong { color: #173c5b; }
a { color: #087f8c; text-decoration: none; overflow-wrap: anywhere; }
img.cover-logo {
  display: block;
  width: 150mm;
  max-width: 100%;
  height: auto;
  object-fit: contain;
  margin: 0 auto 8mm;
}
img.report-image {
  display: block;
  width: 100%;
  max-width: 168mm;
  height: auto;
  margin: 4mm auto 6mm;
  border: 1px solid #b8c9d4;
  border-radius: 6px;
  box-shadow: 0 4px 14px rgba(15, 53, 87, .10);
  break-inside: avoid-page;
}
blockquote {
  margin: 5mm 8mm;
  padding: 4mm 5mm;
  border-left: 4px solid #16a3a3;
  background: #eef9f8;
  color: #36576d;
  font-style: italic;
}
ul, ol { margin: 1.5mm 0 4mm 7mm; padding-left: 5mm; }
li { margin: 1.1mm 0; padding-left: 1mm; }
li::marker { color: #148b91; font-weight: 700; }
table {
  width: 100%;
  margin: 3mm 0 6mm;
  border-collapse: collapse;
  font-family: "Segoe UI", Arial, sans-serif;
  font-size: 8.8pt;
  break-inside: avoid-page;
}
thead { display: table-header-group; }
tr { break-inside: avoid; }
th {
  padding: 2.5mm 2.4mm;
  border: 1px solid #8eacbd;
  background: #124f70;
  color: #fff;
  text-align: left;
  font-weight: 650;
}
td {
  padding: 2.2mm 2.4mm;
  border: 1px solid #b8c9d4;
  vertical-align: top;
}
tbody tr:nth-child(even) { background: #f3f8fa; }
body > table:first-of-type {
  width: 88%;
  margin: 7mm auto 0;
  border: 1px solid #92adbd;
  box-shadow: 0 6px 20px rgba(15, 53, 87, .10);
  font-size: 9.1pt;
}
body > table:first-of-type th {
  background: #0b3a5a;
  text-align: center;
}
body > table:first-of-type td:first-child {
  width: 38%;
  color: #0f3557;
  font-weight: 650;
}
body > blockquote:first-of-type {
  width: 82%;
  margin: 4mm auto 6mm;
  border-left: 0;
  border-top: 1px solid #b8c8d8;
  border-bottom: 1px solid #b8c8d8;
  background: #f4fbfb;
  color: #1b526d;
  font: 10.3pt "Segoe UI", Arial, sans-serif;
  text-align: center;
}
code {
  padding: .2mm 1mm;
  border-radius: 3px;
  background: #edf2f7;
  color: #9b2c48;
  font: 8.9pt Consolas, "Courier New", monospace;
}
pre {
  margin: 3mm 0 5mm;
  padding: 4mm;
  border: 1px solid #afc2cf;
  border-left: 4px solid #168d94;
  border-radius: 4px;
  background: #f5f8fa;
  color: #17324a;
  font: 8.3pt/1.45 Consolas, "Courier New", monospace;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  break-inside: avoid-page;
}
pre code { padding: 0; background: transparent; color: inherit; }
.diagram {
  margin: 4mm 0 6mm;
  padding: 0;
  border: 1px solid #9db7c7;
  border-radius: 5px;
  background: #fbfdfe;
  break-inside: avoid-page;
}
.diagram-label {
  padding: 2.2mm 4mm;
  background: #dff3f2;
  color: #10566a;
  font: 700 9pt "Segoe UI", Arial, sans-serif;
  text-transform: uppercase;
  letter-spacing: .08em;
}
.diagram pre { margin: 0; border: 0; border-radius: 0; background: transparent; }
hr { margin: 7mm 0; border: 0; border-top: 1px solid #b9c7d2; }
hr.cover-break { visibility: hidden; break-after: page; }
.check { color: #0e7d68; font-family: "Segoe UI Symbol", sans-serif; }
.document-note {
  margin-top: 8mm;
  padding-top: 3mm;
  border-top: 1px solid #d5dee5;
  color: #64748b;
  font: 8pt "Segoe UI", Arial, sans-serif;
  text-align: center;
}
@media print {
  html, body { background: #fff; }
  body { width: auto; margin: 0; padding: 0; }
  a { color: #075f69; }
  h1.title { margin-top: 11mm; }
  .document-note { display: none; }
  * { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
}
"""


def inline(text: str) -> str:
    value = html.escape(text.strip())

    def image_replacement(match: re.Match[str]) -> str:
        alt = match.group(1)
        src = match.group(2)
        css_class = "cover-logo" if "logo" in alt.lower() else "report-image"
        return f'<img class="{css_class}" src="{src}" alt="{alt}">'

    value = re.sub(r"!\[([^]]*)\]\(([^)]+)\)", image_replacement, value)
    value = re.sub(r"`([^`]+)`", r"<code>\1</code>", value)
    value = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", value)
    value = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", value)
    value = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', value)
    value = value.replace("  ", "<br>")
    return value


def render(markdown: str) -> str:
    lines = markdown.splitlines()
    output: list[str] = []
    paragraph: list[str] = []
    list_type: str | None = None
    first_h1 = True
    first_rule = True
    index = 0

    def close_paragraph() -> None:
        if paragraph:
            output.append("<p>" + " ".join(inline(part) for part in paragraph) + "</p>")
            paragraph.clear()

    def close_list() -> None:
        nonlocal list_type
        if list_type:
            output.append(f"</{list_type}>")
            list_type = None

    while index < len(lines):
        raw = lines[index]
        stripped = raw.strip()

        if stripped.startswith("```"):
            close_paragraph()
            close_list()
            language = stripped[3:].strip().lower()
            code_lines: list[str] = []
            index += 1
            while index < len(lines) and not lines[index].strip().startswith("```"):
                code_lines.append(lines[index])
                index += 1
            code = html.escape("\n".join(code_lines))
            if language == "mermaid":
                output.append(
                    '<div class="diagram"><div class="diagram-label">Technical diagram</div>'
                    f"<pre><code>{code}</code></pre></div>"
                )
            else:
                output.append(f'<pre><code class="language-{html.escape(language)}">{code}</code></pre>')
            index += 1
            continue

        if stripped.startswith("|") and index + 1 < len(lines):
            separator = lines[index + 1].strip()
            if re.fullmatch(r"\|?[\s:|-]+\|?", separator) and "-" in separator:
                close_paragraph()
                close_list()
                headers = [cell.strip() for cell in stripped.strip("|").split("|")]
                output.append("<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in headers) + "</tr></thead><tbody>")
                index += 2
                while index < len(lines) and lines[index].strip().startswith("|"):
                    cells = [cell.strip() for cell in lines[index].strip().strip("|").split("|")]
                    output.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in cells) + "</tr>")
                    index += 1
                output.append("</tbody></table>")
                continue

        heading = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if heading:
            close_paragraph()
            close_list()
            level = len(heading.group(1))
            title = heading.group(2)
            classes: list[str] = []
            if level == 1:
                if first_h1:
                    classes.append("title")
                    first_h1 = False
                else:
                    classes.append("chapter")
            elif level == 2 and title == "Detailed Project Report":
                classes.append("subtitle")
            elif level == 2 and title in {"Abstract", "Table of Contents"}:
                classes.append("section-start")
            class_attr = f' class="{" ".join(classes)}"' if classes else ""
            output.append(f"<h{level}{class_attr}>{inline(title)}</h{level}>")
            index += 1
            continue

        if re.fullmatch(r"-{3,}", stripped):
            close_paragraph()
            close_list()
            css_class = ' class="cover-break"' if first_rule else ""
            first_rule = False
            output.append(f"<hr{css_class}>")
            index += 1
            continue

        if stripped.startswith(">"):
            close_paragraph()
            close_list()
            output.append(f"<blockquote>{inline(stripped[1:].strip())}</blockquote>")
            index += 1
            continue

        list_match = re.match(r"^[-*]\s+(.+)$", stripped)
        number_match = re.match(r"^\d+\.\s+(.+)$", stripped)
        if list_match or number_match:
            close_paragraph()
            desired = "ul" if list_match else "ol"
            if list_type != desired:
                close_list()
                output.append(f"<{desired}>")
                list_type = desired
            content = (list_match or number_match).group(1)
            content = re.sub(r"^\[ \]", '<span class="check">☐</span>', html.escape(content))
            content = re.sub(r"^\[x\]", '<span class="check">☑</span>', content, flags=re.I)
            if not content.startswith('<span class="check">'):
                content = inline((list_match or number_match).group(1))
            output.append(f"<li>{content}</li>")
            index += 1
            continue

        if not stripped:
            close_paragraph()
            close_list()
            index += 1
            continue

        close_list()
        paragraph.append(stripped)
        index += 1

    close_paragraph()
    close_list()
    return "\n".join(output)


document = SOURCE.read_text(encoding="utf-8")
content = render(document)
page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AI-Based Intelligent Online Proctoring System — Project Report</title>
  <style>{CSS}</style>
</head>
<body>
{content}
<div class="document-note">Print-ready version generated from PROJECT_REPORT.md</div>
</body>
</html>
"""
TARGET.write_text(page, encoding="utf-8")
print(TARGET)
