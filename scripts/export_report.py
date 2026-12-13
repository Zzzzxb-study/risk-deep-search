#!/usr/bin/env python3
"""
Multi-format exporter for deep-research Markdown reports.
Supports:
  - Single-file styled HTML (.html)
  - Native formatted Microsoft Word (.docx)
  - A4 print-grade PDF (.pdf) via headless Chrome/Edge or Playwright

Usage:
  python export_report.py <input.md> [--formats html,docx,pdf] [--output-dir <dir>] [--title "<title>"]
"""

from __future__ import annotations

import argparse
import html as html_lib
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Iterable, List, Optional, Tuple

import markdown
from bs4 import BeautifulSoup, NavigableString, Tag


def strip_frontmatter(md_text: str) -> str:
    if md_text.startswith("---"):
        parts = md_text.split("---", 2)
        if len(parts) == 3:
            return parts[2].lstrip("\r\n")
    return md_text


def extract_title(md_text: str, fallback: str) -> str:
    for line in md_text.splitlines():
        s = line.strip()
        if s.startswith("# "):
            return s[2:].strip()
    return fallback


def slugify_heading(text: str, idx: int) -> str:
    cleaned = re.sub(r"[^\w\u4e00-\u9fff]+", "-", text.strip()).strip("-")
    return f"sec-{idx}-{cleaned[:32]}" if cleaned else f"sec-{idx}"


def render_markdown_body(md_text: str) -> Tuple[str, List[Tuple[int, str, str]]]:
    """Convert markdown body to HTML and add stable anchor IDs for H2/H3 TOC."""
    md = markdown.Markdown(
        extensions=[
            "tables",
            "fenced_code",
            "sane_lists",
            "nl2br",
            "smarty",
        ],
        extension_configs={"smarty": {"smart_quotes": False}},
    )
    raw_html = md.convert(md_text)
    soup = BeautifulSoup(raw_html, "html.parser")

    toc_items: List[Tuple[int, str, str]] = []
    idx = 0
    for tag in soup.find_all(["h2", "h3"]):
        idx += 1
        level = int(tag.name[1])
        text = tag.get_text(" ", strip=True)
        anchor = slugify_heading(text, idx)
        tag["id"] = anchor
        toc_items.append((level, anchor, text))

    # Wrap tables for horizontal overflow resilience on screen
    for tbl in soup.find_all("table"):
        wrapper = soup.new_tag("div", attrs={"class": "table-wrap"})
        tbl.wrap(wrapper)

    return str(soup), toc_items


def build_html_document(title: str, body_html: str, toc_items: List[Tuple[int, str, str]]) -> str:
    toc_links = []
    for level, anchor, text in toc_items:
        cls = "toc-h2" if level == 2 else "toc-h3"
        toc_links.append(
            f'<a class="{cls}" href="#{html_lib.escape(anchor)}">{html_lib.escape(text)}</a>'
        )
    toc_html = "\n          ".join(toc_links) if toc_links else '<span class="toc-empty">无目录项</span>'

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html_lib.escape(title)}</title>
  <style>
    :root {{
      --primary: #1B365D;
      --accent: #2B6CB0;
      --ink: #1F2937;
      --muted: #5A6577;
      --bg: #F6F8FB;
      --paper: #FFFFFF;
      --border: #DCE3EC;
      --stripe: #F8FAFC;
      --callout-bg: #F1F6FC;
      --code-bg: #F3F4F6;
    }}

    * {{
      box-sizing: border-box;
    }}

    html {{
      scroll-behavior: smooth;
    }}

    body {{
      margin: 0;
      padding: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: "PingFang SC", "Microsoft YaHei", "Noto Sans SC", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 15px;
      line-height: 1.78;
      -webkit-font-smoothing: antialiased;
    }}

    .layout {{
      max-width: 1240px;
      margin: 0 auto;
      display: grid;
      grid-template-columns: 260px minmax(0, 1fr);
      gap: 28px;
      padding: 28px 24px 64px;
      align-items: start;
    }}

    .sidebar {{
      position: sticky;
      top: 24px;
      max-height: calc(100vh - 48px);
      overflow-y: auto;
      background: var(--paper);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 18px 16px;
      box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
    }}

    .sidebar-title {{
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--muted);
      margin: 0 0 12px;
      padding-bottom: 8px;
      border-bottom: 1px solid var(--border);
    }}

    .toc {{
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}

    .toc a {{
      color: var(--ink);
      text-decoration: none;
      font-size: 13px;
      line-height: 1.45;
      padding: 4px 8px;
      border-radius: 6px;
      transition: background 0.15s, color 0.15s;
    }}

    .toc a:hover {{
      background: var(--callout-bg);
      color: var(--accent);
    }}

    .toc a.toc-h2 {{
      font-weight: 600;
      color: var(--primary);
      margin-top: 4px;
    }}

    .toc a.toc-h3 {{
      padding-left: 18px;
      font-size: 12.5px;
      color: var(--muted);
    }}

    .paper {{
      background: var(--paper);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 44px 52px 56px;
      box-shadow: 0 4px 24px rgba(15, 23, 42, 0.05);
      min-width: 0;
    }}

    .paper > h1:first-child {{
      margin-top: 0;
      font-size: 27px;
      line-height: 1.35;
      color: var(--primary);
      padding-bottom: 16px;
      border-bottom: 3px solid var(--primary);
      letter-spacing: -0.01em;
    }}

    h2 {{
      margin-top: 36px;
      margin-bottom: 14px;
      font-size: 20px;
      line-height: 1.4;
      color: var(--primary);
      padding-bottom: 6px;
      border-bottom: 1.5px solid var(--border);
      page-break-after: avoid;
      break-after: avoid;
    }}

    h3 {{
      margin-top: 24px;
      margin-bottom: 10px;
      font-size: 16.5px;
      line-height: 1.45;
      color: #1E40AF;
      page-break-after: avoid;
      break-after: avoid;
    }}

    h4 {{
      margin-top: 18px;
      margin-bottom: 8px;
      font-size: 15px;
      color: var(--primary);
    }}

    p {{
      margin: 0 0 12px;
      text-align: justify;
    }}

    ul, ol {{
      margin: 0 0 14px;
      padding-left: 24px;
    }}

    li {{
      margin-bottom: 6px;
    }}

    strong {{
      color: #111827;
    }}

    blockquote {{
      margin: 16px 0 20px;
      padding: 12px 18px;
      background: var(--callout-bg);
      border-left: 4px solid var(--accent);
      border-radius: 0 8px 8px 0;
      color: #263547;
      font-size: 14px;
    }}

    blockquote p:last-child {{
      margin-bottom: 0;
    }}

    hr {{
      border: 0;
      border-top: 1px solid var(--border);
      margin: 28px 0;
    }}

    code {{
      font-family: "Cascadia Code", "JetBrains Mono", Consolas, monospace;
      font-size: 0.88em;
      background: var(--code-bg);
      color: #0F172A;
      padding: 1.5px 5px;
      border-radius: 4px;
    }}

    pre {{
      background: #0F172A;
      color: #E2E8F0;
      padding: 16px 18px;
      border-radius: 8px;
      overflow-x: auto;
      font-size: 13px;
      line-height: 1.6;
      margin: 14px 0 18px;
      page-break-inside: avoid;
    }}

    pre code {{
      background: transparent;
      color: inherit;
      padding: 0;
      font-size: inherit;
    }}

    .table-wrap {{
      width: 100%;
      overflow-x: auto;
      margin: 16px 0 22px;
    }}

    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 13.5px;
      line-height: 1.55;
      border: 1px solid var(--border);
    }}

    thead th {{
      background: var(--primary);
      color: #FFFFFF;
      font-weight: 600;
      text-align: left;
      padding: 10px 12px;
      border: 1px solid #162C4D;
    }}

    tbody td {{
      padding: 9px 12px;
      border: 1px solid var(--border);
      vertical-align: top;
      word-break: break-word;
    }}

    tbody tr:nth-child(even) {{
      background: var(--stripe);
    }}

    tr {{
      page-break-inside: avoid;
      break-inside: avoid;
    }}

    a {{
      color: var(--accent);
      text-decoration: none;
    }}

    a:hover {{
      text-decoration: underline;
    }}

    .report-footer {{
      margin-top: 40px;
      padding-top: 14px;
      border-top: 1px solid var(--border);
      font-size: 12px;
      color: var(--muted);
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
    }}

    @media (max-width: 960px) {{
      .layout {{
        grid-template-columns: 1fr;
        padding: 16px;
      }}
      .sidebar {{
        position: static;
        max-height: none;
      }}
      .paper {{
        padding: 28px 22px;
      }}
    }}

    @page {{
      size: A4;
      margin: 16mm 14mm 18mm 14mm;
    }}

    @media print {{
      body {{
        background: #FFFFFF;
        font-size: 10.5pt;
        line-height: 1.62;
      }}
      .layout {{
        display: block;
        max-width: none;
        padding: 0;
        margin: 0;
      }}
      .sidebar {{
        display: none !important;
      }}
      .paper {{
        border: none;
        box-shadow: none;
        border-radius: 0;
        padding: 0;
      }}
      .paper > h1:first-child {{
        font-size: 18pt;
      }}
      h2 {{
        font-size: 13.5pt;
        margin-top: 18pt;
      }}
      h3 {{
        font-size: 11.5pt;
        margin-top: 13pt;
      }}
      table {{
        font-size: 8.8pt;
        line-height: 1.45;
      }}
      thead {{
        display: table-header-group;
      }}
      thead th {{
        -webkit-print-color-adjust: exact;
        print-color-adjust: exact;
      }}
      tbody tr:nth-child(even), blockquote, code {{
        -webkit-print-color-adjust: exact;
        print-color-adjust: exact;
      }}
      pre {{
        white-space: pre-wrap;
        word-break: break-word;
        font-size: 8.5pt;
        -webkit-print-color-adjust: exact;
        print-color-adjust: exact;
      }}
      a {{
        color: var(--primary);
      }}
    }}
  </style>
</head>
<body>
  <div class="layout">
    <aside class="sidebar" aria-label="目录导航">
      <div class="sidebar-title">报告目录</div>
      <nav class="toc">
          {toc_html}
      </nav>
    </aside>
    <main class="paper">
      {body_html}
      <footer class="report-footer">
        <span>Generated by deep-research skill</span>
        <span>{html_lib.escape(title)}</span>
      </footer>
    </main>
  </div>
</body>
</html>
"""


def set_run_font(run, latin_font: str = "Calibri", east_asia_font: str = "微软雅黑", size_pt: Optional[float] = None, bold: Optional[bool] = None, italic: Optional[bool] = None, color_rgb: Optional[Tuple[int, int, int]] = None) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor

    run.font.name = latin_font
    rpr = run._r.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), latin_font)
    rfonts.set(qn("w:hAnsi"), latin_font)
    rfonts.set(qn("w:eastAsia"), east_asia_font)
    rfonts.set(qn("w:cs"), latin_font)

    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color_rgb is not None:
        run.font.color.rgb = RGBColor(*color_rgb)


def set_cell_shading(cell, hex_color: str) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def set_cell_margins(cell, top: int = 80, bottom: int = 80, left: int = 120, right: int = 120) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def set_table_borders(table, color: str = "CBD5E1") -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), color)
        borders.append(b)
    tbl_pr.append(borders)


def set_paragraph_callout(paragraph, fill_hex: str = "F1F6FC", border_hex: str = "2B6CB0") -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    ppr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    ppr.append(shd)

    pbdr = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), "18")
    left.set(qn("w:space"), "8")
    left.set(qn("w:color"), border_hex)
    pbdr.append(left)
    ppr.append(pbdr)


def append_inline_runs(paragraph, node, bold: bool = False, italic: bool = False, is_code: bool = False, base_size: float = 10.5, base_color: Tuple[int, int, int] = (31, 41, 55)) -> None:
    if isinstance(node, NavigableString):
        text = str(node)
        if not text:
            return
        run = paragraph.add_run(text)
        if is_code:
            set_run_font(run, latin_font="Consolas", east_asia_font="微软雅黑", size_pt=max(base_size - 1.0, 8.5), bold=bold, italic=italic, color_rgb=(15, 23, 42))
        else:
            set_run_font(run, size_pt=base_size, bold=bold, italic=italic, color_rgb=base_color)
        return

    if not isinstance(node, Tag):
        return

    name = node.name.lower()
    if name == "br":
        paragraph.add_run("\n")
        return
    if name in ("strong", "b"):
        for child in node.children:
            append_inline_runs(paragraph, child, bold=True, italic=italic, is_code=is_code, base_size=base_size, base_color=base_color)
        return
    if name in ("em", "i"):
        for child in node.children:
            append_inline_runs(paragraph, child, bold=bold, italic=True, is_code=is_code, base_size=base_size, base_color=base_color)
        return
    if name == "code":
        for child in node.children:
            append_inline_runs(paragraph, child, bold=bold, italic=italic, is_code=True, base_size=base_size, base_color=base_color)
        return
    if name == "a":
        for child in node.children:
            append_inline_runs(paragraph, child, bold=bold, italic=italic, is_code=is_code, base_size=base_size, base_color=(43, 108, 176))
        return

    for child in node.children:
        append_inline_runs(paragraph, child, bold=bold, italic=italic, is_code=is_code, base_size=base_size, base_color=base_color)


def add_page_number_footer(section, title: str) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    header = section.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hrun = hp.add_run(title[:64])
    set_run_font(hrun, size_pt=8.5, color_rgb=(120, 130, 145))

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = fp.add_run("第 ")
    set_run_font(r1, size_pt=8.5, color_rgb=(120, 130, 145))

    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    fp._p.append(fld)

    r2 = fp.add_run(" 页")
    set_run_font(r2, size_pt=8.5, color_rgb=(120, 130, 145))


def export_docx(body_html: str, title: str, out_path: Path) -> None:
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Mm, Pt

    doc = Document()

    for section in doc.sections:
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        section.top_margin = Mm(20)
        section.bottom_margin = Mm(20)
        section.left_margin = Mm(18)
        section.right_margin = Mm(18)
        add_page_number_footer(section, title)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(10.5)
    normal_style.paragraph_format.line_spacing = 1.35
    normal_style.paragraph_format.space_after = Pt(6)

    soup = BeautifulSoup(body_html, "html.parser")

    def render_list(list_tag: Tag, depth: int = 0) -> None:
        ordered = list_tag.name.lower() == "ol"
        for i, li in enumerate(list_tag.find_all("li", recursive=False), start=1):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.25 * (depth + 1))
            p.paragraph_format.first_line_indent = Inches(-0.18)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.3

            bullet = f"{i}. " if ordered else ("• " if depth == 0 else "◦ ")
            brun = p.add_run(bullet)
            set_run_font(brun, size_pt=10.0, bold=ordered, color_rgb=(27, 54, 93))

            nested_lists: List[Tag] = []
            for child in li.children:
                if isinstance(child, Tag) and child.name.lower() in ("ul", "ol"):
                    nested_lists.append(child)
                elif isinstance(child, Tag) and child.name.lower() == "p":
                    for sub in child.children:
                        append_inline_runs(p, sub, base_size=10.0)
                else:
                    append_inline_runs(p, child, base_size=10.0)

            for sub_list in nested_lists:
                render_list(sub_list, depth=depth + 1)

    def render_table(tbl_tag: Tag) -> None:
        rows_data: List[Tuple[bool, List[Tag]]] = []
        thead = tbl_tag.find("thead")
        if thead:
            for tr in thead.find_all("tr", recursive=False):
                cells = tr.find_all(["th", "td"], recursive=False)
                if cells:
                    rows_data.append((True, cells))
        tbody = tbl_tag.find("tbody") or tbl_tag
        for tr in tbody.find_all("tr", recursive=False):
            if thead and tr.parent == thead:
                continue
            cells = tr.find_all(["th", "td"], recursive=False)
            if cells:
                is_hdr = all(c.name.lower() == "th" for c in cells)
                rows_data.append((is_hdr, cells))

        if not rows_data:
            return
        max_cols = max(len(r[1]) for r in rows_data)
        table = doc.add_table(rows=len(rows_data), cols=max_cols)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True
        set_table_borders(table)

        for r_idx, (is_hdr, cells) in enumerate(rows_data):
            tr_obj = table.rows[r_idx]
            tr_pr = tr_obj._tr.get_or_add_trPr()
            tr_pr.append(OxmlElement("w:cantSplit"))
            if is_hdr:
                tr_pr.append(OxmlElement("w:tblHeader"))

            for c_idx in range(max_cols):
                cell = tr_obj.cells[c_idx]
                set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
                if is_hdr:
                    set_cell_shading(cell, "1B365D")
                elif r_idx % 2 == 0:
                    set_cell_shading(cell, "F8FAFC")

                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.2

                if c_idx < len(cells):
                    src_cell = cells[c_idx]
                    color = (255, 255, 255) if is_hdr else (31, 41, 55)
                    for child in src_cell.children:
                        append_inline_runs(
                            p,
                            child,
                            bold=is_hdr,
                            base_size=9.0,
                            base_color=color,
                        )

        spacer = doc.add_paragraph()
        spacer.paragraph_format.space_before = Pt(0)
        spacer.paragraph_format.space_after = Pt(4)

    def walk_blocks(container: Tag) -> None:
        for child in container.children:
            if not isinstance(child, Tag):
                continue
            name = child.name.lower()
            if name == "div":
                walk_blocks(child)
            elif name in ("h1", "h2", "h3", "h4"):
                level = int(name[1])
                sizes = {1: 18.0, 2: 14.0, 3: 11.8, 4: 10.8}
                colors = {1: (27, 54, 93), 2: (27, 54, 93), 3: (30, 64, 175), 4: (27, 54, 93)}
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(14 if level <= 2 else 10)
                p.paragraph_format.space_after = Pt(6 if level <= 2 else 4)
                p.paragraph_format.keep_with_next = True
                if level == 1:
                    ppr = p._p.get_or_add_pPr()
                    pbdr = OxmlElement("w:pBdr")
                    bottom = OxmlElement("w:bottom")
                    bottom.set(qn("w:val"), "single")
                    bottom.set(qn("w:sz"), "12")
                    bottom.set(qn("w:space"), "4")
                    bottom.set(qn("w:color"), "1B365D")
                    pbdr.append(bottom)
                    ppr.append(pbdr)
                run = p.add_run(child.get_text(" ", strip=True))
                set_run_font(run, size_pt=sizes[level], bold=True, color_rgb=colors[level])
            elif name == "p":
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(6)
                p.paragraph_format.line_spacing = 1.38
                for sub in child.children:
                    append_inline_runs(p, sub, base_size=10.5)
            elif name in ("ul", "ol"):
                render_list(child, depth=0)
            elif name == "blockquote":
                text_blocks = child.find_all("p") or [child]
                for blk in text_blocks:
                    p = doc.add_paragraph()
                    p.paragraph_format.left_indent = Inches(0.2)
                    p.paragraph_format.space_before = Pt(4)
                    p.paragraph_format.space_after = Pt(6)
                    p.paragraph_format.line_spacing = 1.32
                    set_paragraph_callout(p)
                    for sub in blk.children:
                        append_inline_runs(p, sub, base_size=9.8, base_color=(38, 53, 71))
            elif name == "pre":
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.15)
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after = Pt(6)
                p.paragraph_format.line_spacing = 1.15
                set_paragraph_callout(p, fill_hex="F3F4F6", border_hex="64748B")
                run = p.add_run(child.get_text())
                set_run_font(run, latin_font="Consolas", east_asia_font="微软雅黑", size_pt=8.8, color_rgb=(15, 23, 42))
            elif name == "table":
                render_table(child)
            elif name == "hr":
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after = Pt(6)
                ppr = p._p.get_or_add_pPr()
                pbdr = OxmlElement("w:pBdr")
                bottom = OxmlElement("w:bottom")
                bottom.set(qn("w:val"), "single")
                bottom.set(qn("w:sz"), "4")
                bottom.set(qn("w:space"), "1")
                bottom.set(qn("w:color"), "DCE3EC")
                pbdr.append(bottom)
                ppr.append(pbdr)

    walk_blocks(soup)
    doc.save(str(out_path))


def find_chromium_binary() -> Optional[str]:
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def export_pdf(html_path: Path, pdf_path: Path) -> None:
    file_url = html_path.resolve().as_uri()
    browser = find_chromium_binary()
    errors: List[str] = []

    if browser:
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path.resolve()}",
            file_url,
        ]
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if pdf_path.exists() and pdf_path.stat().st_size > 1000:
                with open(pdf_path, "rb") as f:
                    if f.read(5) == b"%PDF-":
                        return
            errors.append(f"Chromium CLI failed (rc={proc.returncode}): {proc.stderr.strip()[:300]}")
        except Exception as exc:
            errors.append(f"Chromium CLI exception: {exc}")

    # Fallback: Playwright Chromium
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            br = p.chromium.launch(headless=True)
            page = br.new_page()
            page.goto(file_url, wait_until="networkidle")
            page.pdf(
                path=str(pdf_path.resolve()),
                format="A4",
                print_background=True,
                margin={"top": "16mm", "right": "14mm", "bottom": "18mm", "left": "14mm"},
            )
            br.close()
        if pdf_path.exists() and pdf_path.stat().st_size > 1000:
            return
        errors.append("Playwright PDF produced empty file")
    except Exception as exc:
        errors.append(f"Playwright fallback exception: {exc}")

    raise RuntimeError("PDF export failed:\n" + "\n".join(errors))


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Export deep-research Markdown report to HTML, Word (.docx), and PDF.")
    parser.add_argument("input_md", help="Path to source Markdown report")
    parser.add_argument(
        "--formats",
        default="html,docx,pdf",
        help="Comma-separated output formats (subset of: html,docx,pdf). Default: html,docx,pdf",
    )
    parser.add_argument(
        "--output-dir",
        default="",
        help="Output directory (defaults to same directory as input_md)",
    )
    parser.add_argument("--title", default="", help="Optional override document title")
    args = parser.parse_args(list(argv) if argv is not None else None)

    in_path = Path(args.input_md).resolve()
    if not in_path.exists():
        print(f"ERROR: Input file not found: {in_path}", file=sys.stderr)
        return 1

    out_dir = Path(args.output_dir).resolve() if args.output_dir else in_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = in_path.stem

    requested = [f.strip().lower() for f in args.formats.split(",") if f.strip()]
    valid = {"html", "docx", "pdf"}
    invalid = set(requested) - valid
    if invalid:
        print(f"ERROR: Unsupported formats: {invalid}", file=sys.stderr)
        return 1

    md_raw = in_path.read_text(encoding="utf-8")
    md_text = strip_frontmatter(md_raw)
    title = args.title.strip() or extract_title(md_text, stem)
    body_html, toc_items = render_markdown_body(md_text)
    full_html = build_html_document(title, body_html, toc_items)

    html_path = out_dir / f"{stem}.html"
    need_html_file = ("html" in requested) or ("pdf" in requested)
    if need_html_file:
        html_path.write_text(full_html, encoding="utf-8")
        if "html" in requested:
            print(f"[OK] HTML -> {html_path} ({html_path.stat().st_size:,} bytes)")

    if "docx" in requested:
        docx_path = out_dir / f"{stem}.docx"
        export_docx(body_html, title, docx_path)
        print(f"[OK] DOCX -> {docx_path} ({docx_path.stat().st_size:,} bytes)")

    if "pdf" in requested:
        pdf_path = out_dir / f"{stem}.pdf"
        export_pdf(html_path, pdf_path)
        print(f"[OK] PDF  -> {pdf_path} ({pdf_path.stat().st_size:,} bytes)")
        if "html" not in requested and html_path.exists():
            html_path.unlink()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
