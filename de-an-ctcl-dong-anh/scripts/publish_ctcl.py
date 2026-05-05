#!/usr/bin/env python3
"""Publish a CTCL Markdown draft to Markdown, DOCX, and PDF."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    chars = []
    for char in ascii_text.lower():
        if char.isalnum():
            chars.append(char)
        elif char in {" ", "-", "_", "."}:
            chars.append("-")
    slug = "".join(chars).strip("-")
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug or "de-an-ctcl"


def run(command: list[str]) -> None:
    try:
        subprocess.run(command, check=True)
    except FileNotFoundError as exc:
        raise RuntimeError(f"Không tìm thấy lệnh: {command[0]}") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"Lệnh thất bại ({exc.returncode}): {' '.join(command)}") from exc


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
ET.register_namespace("w", W_NS)


def w_tag(name: str) -> str:
    return f"{{{W_NS}}}{name}"


def paragraph_text(paragraph: ET.Element) -> str:
    return "".join(node.text or "" for node in paragraph.findall(f".//{w_tag('t')}"))


def ensure_child(parent: ET.Element, tag: str, index: int = 0) -> ET.Element:
    child = parent.find(w_tag(tag))
    if child is None:
        child = ET.Element(w_tag(tag))
        parent.insert(index, child)
    return child


def set_paragraph_alignment(paragraph: ET.Element, value: str) -> None:
    p_pr = ensure_child(paragraph, "pPr", 0)
    for old in p_pr.findall(w_tag("jc")):
        p_pr.remove(old)
    jc = ET.SubElement(p_pr, w_tag("jc"))
    jc.set(w_tag("val"), value)


def clear_paragraph_indentation(paragraph: ET.Element) -> None:
    p_pr = ensure_child(paragraph, "pPr", 0)
    for ind in p_pr.findall(w_tag("ind")):
        p_pr.remove(ind)


def set_first_line_indent(paragraph: ET.Element, twips: str = "720") -> None:
    p_pr = ensure_child(paragraph, "pPr", 0)
    ind = p_pr.find(w_tag("ind"))
    if ind is None:
        ind = ET.SubElement(p_pr, w_tag("ind"))
    ind.set(w_tag("firstLine"), twips)


def set_paragraph_spacing(paragraph: ET.Element) -> None:
    p_pr = ensure_child(paragraph, "pPr", 0)
    spacing = p_pr.find(w_tag("spacing"))
    if spacing is None:
        spacing = ET.SubElement(p_pr, w_tag("spacing"))
    spacing.set(w_tag("before"), "0")
    spacing.set(w_tag("after"), "120")
    spacing.set(w_tag("line"), "360")
    spacing.set(w_tag("lineRule"), "auto")


def set_run_font(run: ET.Element, size_half_points: str = "28") -> None:
    r_pr = ensure_child(run, "rPr", 0)
    fonts = r_pr.find(w_tag("rFonts"))
    if fonts is None:
        fonts = ET.SubElement(r_pr, w_tag("rFonts"))
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        fonts.set(w_tag(attr), "Times New Roman")
    sz = r_pr.find(w_tag("sz"))
    if sz is None:
        sz = ET.SubElement(r_pr, w_tag("sz"))
    sz.set(w_tag("val"), size_half_points)
    sz_cs = r_pr.find(w_tag("szCs"))
    if sz_cs is None:
        sz_cs = ET.SubElement(r_pr, w_tag("szCs"))
    sz_cs.set(w_tag("val"), size_half_points)


def set_run_bold(run: ET.Element) -> None:
    r_pr = ensure_child(run, "rPr", 0)
    if r_pr.find(w_tag("b")) is None:
        ET.SubElement(r_pr, w_tag("b"))
    if r_pr.find(w_tag("bCs")) is None:
        ET.SubElement(r_pr, w_tag("bCs"))


def is_list_paragraph(paragraph: ET.Element) -> bool:
    p_pr = paragraph.find(w_tag("pPr"))
    return p_pr is not None and p_pr.find(w_tag("numPr")) is not None


def table_text(table: ET.Element) -> str:
    return " ".join(paragraph_text(p) for p in table.findall(f".//{w_tag('p')}"))


def has_drawing(paragraph: ET.Element) -> bool:
    return paragraph.find(f".//{w_tag('drawing')}") is not None


def center_table(table: ET.Element) -> None:
    for paragraph in table.findall(f".//{w_tag('p')}"):
        set_paragraph_alignment(paragraph, "center")


def remove_paragraph_style(paragraph: ET.Element) -> None:
    p_pr = ensure_child(paragraph, "pPr", 0)
    for style in p_pr.findall(w_tag("pStyle")):
        p_pr.remove(style)


def set_cell_borders(cell: ET.Element, value: str) -> None:
    tc_pr = ensure_child(cell, "tcPr", 0)
    borders = tc_pr.find(w_tag("tcBorders"))
    if borders is None:
        borders = ET.SubElement(tc_pr, w_tag("tcBorders"))
    for side in ("top", "left", "bottom", "right"):
        border = borders.find(w_tag(side))
        if border is None:
            border = ET.SubElement(borders, w_tag(side))
        border.set(w_tag("val"), value)
        border.set(w_tag("sz"), "0" if value == "nil" else "4")
        border.set(w_tag("space"), "0")
        border.set(w_tag("color"), "auto" if value == "nil" else "000000")


def is_group_table(table: ET.Element) -> bool:
    text = table_text(table)
    return "Trưởng nhóm:" in text and "Thành viên:" in text


def is_cover_approval_table(table: ET.Element) -> bool:
    text = table_text(table)
    return "Ngày phê duyệt:" in text and "Ngày xây dựng:" in text


def is_administrative_header_table(table: ET.Element) -> bool:
    text = table_text(table)
    return (
        "BỆNH VIỆN ĐA KHOA ĐÔNG ANH" in text
        and "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM" in text
        and "Độc lập - Tự do - Hạnh phúc" in text
    )


def is_bm01_priority_table(table: ET.Element) -> bool:
    text = table_text(table)
    return "Vấn đề chất lượng" in text and "(A+B)*2C" in text


def is_bm03_solution_table(table: ET.Element) -> bool:
    text = table_text(table)
    return (
        "Nguyên nhân/Vấn đề" in text
        and "Mục tiêu" in text
        and "Giải pháp" in text
        and "Hoạt động" in text
    )


def set_table_width(table: ET.Element, width: str) -> None:
    tbl_pr = ensure_child(table, "tblPr", 0)
    tbl_w = tbl_pr.find(w_tag("tblW"))
    if tbl_w is None:
        tbl_w = ET.SubElement(tbl_pr, w_tag("tblW"))
    tbl_w.set(w_tag("w"), width)
    tbl_w.set(w_tag("type"), "dxa")
    tbl_jc = tbl_pr.find(w_tag("jc"))
    if tbl_jc is None:
        tbl_jc = ET.SubElement(tbl_pr, w_tag("jc"))
    tbl_jc.set(w_tag("val"), "center")


def set_table_grid_widths(table: ET.Element, widths: tuple[str, ...]) -> None:
    grid = table.find(w_tag("tblGrid"))
    if grid is None:
        grid = ET.SubElement(table, w_tag("tblGrid"))
    for col in list(grid.findall(w_tag("gridCol"))):
        grid.remove(col)
    for width in widths:
        col = ET.SubElement(grid, w_tag("gridCol"))
        col.set(w_tag("w"), width)

    for row in table.findall(w_tag("tr")):
        cells = row.findall(w_tag("tc"))
        for cell, width in zip(cells, widths):
            tc_pr = ensure_child(cell, "tcPr", 0)
            tc_w = tc_pr.find(w_tag("tcW"))
            if tc_w is None:
                tc_w = ET.SubElement(tc_pr, w_tag("tcW"))
            tc_w.set(w_tag("w"), width)
            tc_w.set(w_tag("type"), "dxa")


def set_table_layout(table: ET.Element, layout: str = "bordered") -> None:
    no_borders = layout != "bordered"
    tbl_pr = ensure_child(table, "tblPr", 0)
    if no_borders:
        set_table_width(table, "9350")

    borders = tbl_pr.find(w_tag("tblBorders"))
    if borders is None:
        borders = ET.SubElement(tbl_pr, w_tag("tblBorders"))
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border = borders.find(w_tag(side))
        if border is None:
            border = ET.SubElement(borders, w_tag(side))
        border.set(w_tag("val"), "nil" if no_borders else "single")
        border.set(w_tag("sz"), "0" if no_borders else "4")
        border.set(w_tag("space"), "0")
        border.set(w_tag("color"), "auto" if no_borders else "000000")

    for row in table.findall(w_tag("tr")):
        tr_pr = ensure_child(row, "trPr", 0)
        if tr_pr.find(w_tag("cantSplit")) is None:
            ET.SubElement(tr_pr, w_tag("cantSplit"))
        tr_height = tr_pr.find(w_tag("trHeight"))
        if tr_height is None:
            tr_height = ET.SubElement(tr_pr, w_tag("trHeight"))
        tr_height.set(w_tag("val"), "420")
        tr_height.set(w_tag("hRule"), "atLeast")

    for cell in table.findall(f".//{w_tag('tc')}"):
        set_cell_borders(cell, "nil" if no_borders else "single")
        tc_pr = ensure_child(cell, "tcPr", 0)
        v_align = tc_pr.find(w_tag("vAlign"))
        if v_align is None:
            v_align = ET.SubElement(tc_pr, w_tag("vAlign"))
        v_align.set(w_tag("val"), "center")
        for paragraph in cell.findall(w_tag("p")):
            remove_paragraph_style(paragraph)

    if layout == "group":
        set_table_grid_widths(table, ("1800", "7550"))
        for row in table.findall(w_tag("tr")):
            cells = row.findall(w_tag("tc"))
            if len(cells) >= 2:
                for paragraph in cells[0].findall(w_tag("p")):
                    set_paragraph_alignment(paragraph, "right")
                    for run in paragraph.findall(w_tag("r")):
                        set_run_font(run, "26")
                for paragraph in cells[1].findall(w_tag("p")):
                    set_paragraph_alignment(paragraph, "left")
                    for run in paragraph.findall(w_tag("r")):
                        set_run_font(run, "26")
    elif layout == "center_no_border":
        set_table_width(table, "10000")
        set_table_grid_widths(table, ("5000", "5000"))
        for paragraph in table.findall(f".//{w_tag('p')}"):
            set_paragraph_alignment(paragraph, "center")
            for run in paragraph.findall(w_tag("r")):
                set_run_font(run, "22")


def set_wide_bm01_layout(table: ET.Element) -> None:
    set_table_width(table, "15500")
    set_table_grid_widths(table, ("700", "4300", "1300", "1300", "1300", "1700", "4900"))
    for paragraph in table.findall(f".//{w_tag('p')}"):
        set_paragraph_alignment(paragraph, "center")
        clear_paragraph_indentation(paragraph)
        for run in paragraph.findall(w_tag("r")):
            set_run_font(run, "28")


def set_wide_bm03_layout(table: ET.Element) -> None:
    set_table_width(table, "15500")
    set_table_grid_widths(table, ("700", "3300", "3500", "3400", "4600"))
    for row_index, row in enumerate(table.findall(w_tag("tr"))):
        cells = row.findall(w_tag("tc"))
        for cell_index, cell in enumerate(cells):
            for paragraph in cell.findall(w_tag("p")):
                clear_paragraph_indentation(paragraph)
                set_paragraph_alignment(paragraph, "center" if cell_index == 0 else "left")
                for run in paragraph.findall(w_tag("r")):
                    set_run_font(run, "28")
                    if row_index == 0:
                        set_run_bold(run)


def mark_page_break_before(paragraph: ET.Element) -> None:
    p_pr = ensure_child(paragraph, "pPr", 0)
    if p_pr.find(w_tag("pageBreakBefore")) is None:
        ET.SubElement(p_pr, w_tag("pageBreakBefore"))


def has_page_break(paragraph: ET.Element) -> bool:
    return any(
        br.get(w_tag("type")) == "page" for br in paragraph.findall(f".//{w_tag('br')}")
    )


def first_paragraph(element: ET.Element) -> ET.Element | None:
    if element.tag == w_tag("p"):
        return element
    if element.tag == w_tag("tbl"):
        return element.find(f".//{w_tag('p')}")
    return None


def normalize_page_break_paragraph(paragraph: ET.Element) -> None:
    if not has_page_break(paragraph):
        return
    for run in list(paragraph.findall(w_tag("r"))):
        paragraph.remove(run)
    p_pr = ensure_child(paragraph, "pPr", 0)
    sect_pr = p_pr.find(w_tag("sectPr"))
    if sect_pr is None:
        sect_pr = ET.SubElement(p_pr, w_tag("sectPr"))
    sect_type = sect_pr.find(w_tag("type"))
    if sect_type is None:
        sect_type = ET.SubElement(sect_pr, w_tag("type"))
    sect_type.set(w_tag("val"), "nextPage")
    pg_sz = sect_pr.find(w_tag("pgSz"))
    if pg_sz is None:
        pg_sz = ET.SubElement(sect_pr, w_tag("pgSz"))
    pg_sz.set(w_tag("w"), "11907")
    pg_sz.set(w_tag("h"), "16840")
    pg_sz.set(w_tag("code"), "9")
    pg_mar = sect_pr.find(w_tag("pgMar"))
    if pg_mar is None:
        pg_mar = ET.SubElement(sect_pr, w_tag("pgMar"))
    pg_mar.set(w_tag("top"), "1134")
    pg_mar.set(w_tag("right"), "850")
    pg_mar.set(w_tag("bottom"), "1134")
    pg_mar.set(w_tag("left"), "1701")
    pg_mar.set(w_tag("header"), "720")
    pg_mar.set(w_tag("footer"), "720")
    pg_mar.set(w_tag("gutter"), "0")


def make_section_break_paragraph(landscape: bool = False, compact_margins: bool = False) -> ET.Element:
    paragraph = ET.Element(w_tag("p"))
    p_pr = ET.SubElement(paragraph, w_tag("pPr"))
    sect_pr = ET.SubElement(p_pr, w_tag("sectPr"))
    sect_type = ET.SubElement(sect_pr, w_tag("type"))
    sect_type.set(w_tag("val"), "nextPage")
    pg_sz = ET.SubElement(sect_pr, w_tag("pgSz"))
    if landscape:
        pg_sz.set(w_tag("w"), "16840")
        pg_sz.set(w_tag("h"), "11907")
        pg_sz.set(w_tag("orient"), "landscape")
    else:
        pg_sz.set(w_tag("w"), "11907")
        pg_sz.set(w_tag("h"), "16840")
    pg_sz.set(w_tag("code"), "9")
    pg_mar = ET.SubElement(sect_pr, w_tag("pgMar"))
    pg_mar.set(w_tag("top"), "1134")
    pg_mar.set(w_tag("right"), "567" if compact_margins else "850")
    pg_mar.set(w_tag("bottom"), "1134")
    pg_mar.set(w_tag("left"), "567" if compact_margins else "1701")
    pg_mar.set(w_tag("header"), "720")
    pg_mar.set(w_tag("footer"), "720")
    pg_mar.set(w_tag("gutter"), "0")
    return paragraph


def insert_landscape_section(root: ET.Element, start_marker: str, return_markers: tuple[str, ...]) -> None:
    body = root.find(f".//{w_tag('body')}")
    if body is None:
        return
    children = list(body)
    start_index: int | None = None
    return_index: int | None = None
    for index, child in enumerate(children):
        if child.tag != w_tag("p"):
            continue
        text = paragraph_text(child).strip()
        if start_marker in text and start_index is None:
            start_index = index
            continue
        if start_index is not None and any(marker in text for marker in return_markers):
            return_index = index
            break
    if start_index is None:
        return

    body.insert(start_index, make_section_break_paragraph(landscape=False))
    if return_index is not None:
        body.insert(return_index + 1, make_section_break_paragraph(landscape=True, compact_margins=True))


def apply_section_format(root: ET.Element) -> None:
    for sect_pr in root.findall(f".//{w_tag('sectPr')}"):
        pg_sz = sect_pr.find(w_tag("pgSz"))
        if pg_sz is not None and pg_sz.get(w_tag("orient")) == "landscape":
            continue
        pg_sz = sect_pr.find(w_tag("pgSz"))
        if pg_sz is None:
            pg_sz = ET.SubElement(sect_pr, w_tag("pgSz"))
        pg_sz.set(w_tag("w"), "11907")
        pg_sz.set(w_tag("h"), "16840")
        pg_sz.set(w_tag("code"), "9")

        pg_mar = sect_pr.find(w_tag("pgMar"))
        if pg_mar is None:
            pg_mar = ET.SubElement(sect_pr, w_tag("pgMar"))
        pg_mar.set(w_tag("top"), "1134")
        pg_mar.set(w_tag("right"), "850")
        pg_mar.set(w_tag("bottom"), "1134")
        pg_mar.set(w_tag("left"), "1701")
        pg_mar.set(w_tag("header"), "720")
        pg_mar.set(w_tag("footer"), "720")
        pg_mar.set(w_tag("gutter"), "0")


def is_heading_text(text: str) -> bool:
    return bool(
        re.match(r"^(I|II|III|IV|V)\.\s+", text)
        or re.match(r"^\d+(\.\d+)?\.\s+", text)
        or text.startswith("BIỂU MẪU ")
        or text.startswith("PHỤ LỤC ")
        or text in {"Mục tiêu tổng quát:", "Mục tiêu cụ thể:"}
    )


def is_body_paragraph(text: str) -> bool:
    if not text:
        return False
    if is_heading_text(text):
        return False
    center_only_markers = (
        "SỞ Y TẾ HÀ NỘI",
        "BỆNH VIỆN ĐA KHOA ĐÔNG ANH",
        "ĐỀ ÁN CẢI TIẾN CHẤT LƯỢNG",
        "ĐỀ ÁN",
        "CẢI TIẾN CHẤT LƯỢNG TẠI KHOA",
        "KẾ HOẠCH THỰC HIỆN CHI TIẾT",
        "CHỈ SỐ CHẤT LƯỢNG NĂM",
        "Ngày ..... tháng ..... năm 2026",
        "Trưởng khoa/phòng",
        "BS CKII Lê Tràng Lợi",
    )
    if any(marker in text for marker in center_only_markers):
        return False
    return True


def postprocess_docx(docx_path: Path) -> None:
    """Apply print-oriented DOCX formatting that Pandoc Markdown cannot express well."""

    with zipfile.ZipFile(docx_path, "r") as zin:
        files = {name: zin.read(name) for name in zin.namelist()}

    document_xml = files.get("word/document.xml")
    if document_xml is None:
        return

    root = ET.fromstring(document_xml)
    apply_section_format(root)
    insert_landscape_section(
        root,
        "BIỂU MẪU 01:",
        ("2. Phân tích", "2.2.", "BIỂU MẪU 02:"),
    )
    insert_landscape_section(
        root,
        "BIỂU MẪU 03:",
        ("IV. Kế hoạch thực hiện",),
    )
    center_exact = {
        "SỞ Y TẾ HÀ NỘI",
        "BỆNH VIỆN ĐA KHOA ĐÔNG ANH",
        "ĐỀ ÁN CẢI TIẾN CHẤT LƯỢNG",
        "ĐỀ ÁN",
        "CẢI TIẾN CHẤT LƯỢNG TẠI KHOA NGOẠI TỔNG HỢP NĂM 2026",
        "KẾ HOẠCH THỰC HIỆN CHI TIẾT",
        "CHỈ SỐ CHẤT LƯỢNG NĂM 2026",
    }
    center_contains = (
        "Tăng tỷ lệ thành công lần đầu trong thủ thuật đặt ống thông dạ dày",
        "Tên đề án:",
        "Ngày ..... tháng ..... năm 2026",
        "Trưởng khoa/phòng",
        "BS CKII Lê Tràng Lợi",
    )

    for paragraph in root.findall(f".//{w_tag('p')}"):
        normalize_page_break_paragraph(paragraph)

    table_paragraph_ids = {
        id(paragraph)
        for table in root.findall(f".//{w_tag('tbl')}")
        for paragraph in table.findall(f".//{w_tag('p')}")
    }

    for paragraph in root.findall(f".//{w_tag('p')}"):
        text = paragraph_text(paragraph).strip()
        set_paragraph_spacing(paragraph)
        in_table = id(paragraph) in table_paragraph_ids
        if (not in_table and (text in center_exact or any(marker in text for marker in center_contains))) or has_drawing(paragraph):
            remove_paragraph_style(paragraph)
            set_paragraph_alignment(paragraph, "center")
            clear_paragraph_indentation(paragraph)
        elif not in_table and is_heading_text(text):
            remove_paragraph_style(paragraph)
            set_paragraph_alignment(paragraph, "left")
            clear_paragraph_indentation(paragraph)
        elif not in_table and is_body_paragraph(text):
            remove_paragraph_style(paragraph)
            set_paragraph_alignment(paragraph, "both")
            if not is_list_paragraph(paragraph):
                set_first_line_indent(paragraph, "720")
        for run in paragraph.findall(w_tag("r")):
            set_run_font(run)
            if is_heading_text(text):
                set_run_bold(run)
            if text.startswith("Ghi chú: A là mức độ ảnh hưởng"):
                set_run_font(run, "28")
                clear_paragraph_indentation(paragraph)

    table_markers = (
        "GIÁM ĐỐC",
        "TRƯỞNG KHOA/PHÒNG",
        "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM",
        "TRƯỞNG NHÓM CTCL",
        "TỔ CẢI TIẾN CHẤT LƯỢNG",
        "Phụ lục 01/Đề án CTCL",
    )
    for table in root.findall(f".//{w_tag('tbl')}"):
        text = table_text(table)
        if is_group_table(table):
            set_table_layout(table, layout="group")
        elif is_cover_approval_table(table) or is_administrative_header_table(table):
            set_table_layout(table, layout="center_no_border")
        else:
            set_table_layout(table)
        if is_bm01_priority_table(table):
            set_wide_bm01_layout(table)
        if is_bm03_solution_table(table):
            set_wide_bm03_layout(table)
        if any(marker in text for marker in table_markers):
            center_table(table)

    files["word/document.xml"] = ET.tostring(root, encoding="utf-8", xml_declaration=True)

    temp_path = docx_path.with_suffix(".tmp.docx")
    with zipfile.ZipFile(temp_path, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for name, data in files.items():
            zout.writestr(name, data)
    temp_path.replace(docx_path)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export a CTCL Markdown proposal to .md, .docx, and .pdf."
    )
    parser.add_argument("input_md", type=Path, help="Markdown draft to publish")
    parser.add_argument("--out-dir", type=Path, default=Path("dist"), help="Output directory")
    parser.add_argument("--basename", help="Output file basename without extension")
    parser.add_argument(
        "--no-pdf",
        action="store_true",
        help="Skip PDF conversion and only produce Markdown and DOCX",
    )
    args = parser.parse_args()

    input_md = args.input_md.resolve()
    if not input_md.exists():
        print(f"Input file does not exist: {input_md}", file=sys.stderr)
        return 2
    if input_md.suffix.lower() != ".md":
        print("Input file must be a .md Markdown file", file=sys.stderr)
        return 2

    skill_dir = Path(__file__).resolve().parents[1]
    reference_doc = skill_dir / "assets" / "BM08.QLCL14-Mau-De-an-CTCL-2026.docx"
    if not reference_doc.exists():
        print(f"Reference DOCX not found: {reference_doc}", file=sys.stderr)
        return 2

    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    basename = args.basename or slugify(input_md.stem)
    out_md = out_dir / f"{basename}.md"
    out_docx = out_dir / f"{basename}.docx"
    out_pdf = out_dir / f"{basename}.pdf"

    shutil.copyfile(input_md, out_md)

    run(
        [
            "pandoc",
            str(input_md),
            "--from",
            "markdown+pipe_tables+grid_tables",
            "--standalone",
            "--reference-doc",
            str(reference_doc),
            "--resource-path",
            f"{input_md.parent}:{skill_dir / 'assets'}",
            "--output",
            str(out_docx),
        ]
    )
    postprocess_docx(out_docx)

    pdf_status = "skipped"
    if not args.no_pdf:
        converter = shutil.which("libreoffice") or shutil.which("soffice")
        if converter is None:
            pdf_status = "failed: không tìm thấy libreoffice/soffice"
        else:
            try:
                run(
                    [
                        converter,
                        "--headless",
                        "--convert-to",
                        "pdf",
                        "--outdir",
                        str(out_dir),
                        str(out_docx),
                    ]
                )
                pdf_status = "created" if out_pdf.exists() else "failed: PDF không được tạo"
            except RuntimeError as exc:
                pdf_status = f"failed: {exc}"

    print(f"MD:   {out_md}")
    print(f"DOCX: {out_docx}")
    print(f"PDF:  {out_pdf if pdf_status == 'created' else pdf_status}")
    return 0 if pdf_status in {"created", "skipped"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
