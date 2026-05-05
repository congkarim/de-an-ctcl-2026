---
name: de-an-ctcl-dong-anh
description: Create, review, revise, and publish Vietnamese hospital quality-improvement project documents for Bệnh viện Đa khoa Đông Anh using the 2026 BM08.QLCL14 CTCL template. Use when the user provides only a topic or asks to draft, analyze, format, check, export, or print a "đề án cải tiến chất lượng", "đề án CTCL", "chỉ số chất lượng", or related QLCL/CTCL document in .md, .docx, or .pdf.
---

# Đề Án CTCL Đông Anh

## Overview

Use this skill to act as a CTCL drafting agent for Bệnh viện Đa khoa Đông Anh. The agent turns a short topic into a confirmed project scope, drafts the full proposal in Vietnamese, checks it against the hospital template and quality-improvement logic, revises it, and publishes printable `.md`, `.docx`, and `.pdf` files.

## Core Workflow

1. Read `references/the-thuc-va-bo-cuc.md` first for the required document structure, tone, layout, and evaluation checklist.
2. If exact source wording or table shape is needed, inspect `references/mau-de-an-ctcl-2026.md`; the original Word template is in `assets/BM08.QLCL14-Mau-De-an-CTCL-2026.docx`.
3. If the user gives only a topic, analyze it before drafting:
   - Convert the topic into a formal CTCL title.
   - Identify the khoa/phòng, care process, target population, likely quality gap, baseline data needed, indicator numerator/denominator, SMART target, intervention ideas, timeline, and risks.
   - State assumptions and missing information.
   - Ask the user to confirm the topic/scope before writing the full proposal.
4. After confirmation, draft the complete proposal using the required sections and tables. Use placeholders like `[bổ sung số liệu nền]` only when data cannot be inferred responsibly.
5. Run a self-review against the checklist in `references/the-thuc-va-bo-cuc.md`, then revise the draft before presenting or exporting.
6. Publish with `scripts/publish_ctcl.py` when files are requested.

## Topic Confirmation

For a short topic, reply with a concise confirmation block before drafting:

- `Tên đề án đề xuất`: formal title.
- `Vấn đề chất lượng`: one sentence describing the measurable gap.
- `Phạm vi`: khoa/phòng, population, process step, timeframe.
- `Chỉ số chính`: numerator, denominator, target, measurement frequency.
- `Giải pháp dự kiến`: 3-6 interventions.
- `Thông tin cần xác nhận`: missing baseline, responsible team, dates, budget, or local workflow constraints.

Do not proceed to the full proposal until the user confirms or instructs to continue with assumptions.

## Drafting Rules

- Write in formal Vietnamese administrative style, Times New Roman-compatible Markdown, restrained and factual.
- Preserve the BM08.QLCL14 structure: cover page, administrative header, sections I-IV, signature blocks, Phụ lục 01, and QTQL/QLCL/14/BM01 quality indicator sheet.
- For administrative header tables and signature tables, use Markdown pipe tables with centered alignment markers (`|:---:|:---:|`), not raw HTML tables. Raw HTML tables are readable in Markdown but can flatten into loose text in DOCX/PDF. The publisher script applies final DOCX centering after Pandoc conversion.
- The cover approval table (`GIÁM ĐỐC` / `TRƯỞNG KHOA/PHÒNG`) and administrative national-heading table (`BỆNH VIỆN...` / `CỘNG HÒA...`) are layout tables for print output: keep the Markdown pipe table structure, but the publisher removes visible borders and reduces font size if needed.
- For the cover-page "Nhóm thực hiện" list, use a two-column Markdown table only for alignment, with right-aligned role labels and left-aligned names (`|---:|:---|`). The publisher removes borders from this group table.
- DOCX/PDF print layout must use A4 with margins: left 3 cm, top 2 cm, right 1.5 cm, bottom 2 cm. Body paragraphs must use Times New Roman 14, justified, with first-line indent 1.27 cm; headings must use Times New Roman 14, bold, without first-line indent.
- `BIỂU MẪU 01` and `BIỂU MẪU 03` must start on new A4 landscape pages in DOCX/PDF. Use the publisher script rather than manual HTML/CSS to enforce this.
- Do not let large tables start at the bottom of one page and spill awkwardly to the next. Move the whole form/table to a new page, and prevent table rows from splitting across pages in DOCX/PDF.
- Keep Section I to approximately one page and connect the problem to patient safety, service quality, operational efficiency, or compliance.
- Make objectives quantitative and SMART. Avoid vague targets such as "nâng cao nhận thức" unless paired with a measurable indicator.
- Include at least one outcome/process indicator with a clear formula, source, collection role, frequency, and target.
- Use before-after time series design unless the user specifies another method.
- Include priority selection, cause analysis, interventions, implementation schedule, resources, budget, recommendations, and scale-up potential.
- When evidence is not provided, phrase it as local rationale or commonly accepted QI practice; do not invent external citations.

## Review And Revision

Before finalizing, check and revise for:

- Completeness: every required section/table/signature block exists.
- CTCL logic: problem, causes, interventions, indicators, timeline, and resources align.
- SMART quality: target is measurable, realistic, and time-bound.
- Measurement quality: numerator/denominator, sampling, frequency, and data source are explicit.
- Document style: correct hospital name, national heading, section numbering, bold headings, formal tone, and no casual language.
- Print readiness: tables are readable in DOCX/PDF; `BIỂU MẪU 01` and `BIỂU MẪU 03` are landscape, administrative layout tables are borderless, and wide tables do not break awkwardly.

Show a short evaluation summary with pass/fail or improvement notes, then provide the revised content or exported paths.

## Publishing

Use the publisher script from the skill folder:

```bash
python3 de-an-ctcl-dong-anh/scripts/publish_ctcl.py path/to/de-an.md --out-dir path/to/output
```

The script copies the Markdown file, creates `.docx` with the hospital reference DOCX, and creates `.pdf` through LibreOffice when available. If PDF export fails, leave the `.md` and `.docx` and report the failure clearly.

## Resources

- `references/the-thuc-va-bo-cuc.md`: condensed structure, format, and rubric.
- `references/mau-de-an-ctcl-2026.md`: Markdown extraction of the source Word template.
- `assets/BM08.QLCL14-Mau-De-an-CTCL-2026.docx`: original reference template for Pandoc styling.
- `assets/logo-dong-anh.png`: logo extracted from the template.
- `scripts/publish_ctcl.py`: export helper for `.md`, `.docx`, and `.pdf`.
