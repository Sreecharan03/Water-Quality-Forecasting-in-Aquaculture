"""Assemble docs/thesis/*.md into one Word draft, and build viva slides. Run from the repo root:  python tools/build_thesis_files.py
Needs python-docx and python-pptx. Reads only documentation and the figures built from aggregate results."""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt as DPt, RGBColor as DRGB
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Inches, Pt

T = Path("docs/thesis")
TITLE = "An aquatic model for water quality prediction and interpretation using explainable AI"
FIGS = {"ch05_results.md": [("fig1_final_test_forecasts.png", "Sealed final test: average miss of the app and of the two simple guesses, with 99% intervals."),
                            ("fig2_final_test_ranges.png", "Sealed final test: how often the real value fell inside the range (target 90%)."),
                            ("fig3_final_test_alert.png", "Sealed final test: how well each method ranks low-oxygen moments.")]}
ORDER = ["abstract.md", "ch01_introduction.md", "ch02_literature.md", "ch03_data.md", "ch04_methods.md", "ch05_results.md", "ch06_explanations.md",
         "ch07_system.md", "ch08_discussion.md", "ch09_conclusion.md"]


def runs(par, text: str) -> None:
    """Inline **bold**, *italic* and `code`."""
    for tok in re.split(r"(\*\*[^*]+\*\*|`[^`]+`|(?<![\w*])\*[^*\n]+\*(?![\w*]))", text):
        if not tok:
            continue
        if tok.startswith("**"):
            par.add_run(tok[2:-2]).bold = True
        elif tok.startswith("`"):
            r = par.add_run(tok[1:-1])
            r.font.name, r.font.size = "Consolas", DPt(10)
        elif tok.startswith("*") and tok.endswith("*"):
            par.add_run(tok[1:-1]).italic = True
        else:
            par.add_run(tok)


def add_table(doc, lines: list[str]) -> None:
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in lines if not re.fullmatch(r"\s*\|[-:| ]+\|\s*", ln)]
    n = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=n)
    t.style = "Light Grid Accent 1"
    for i, row in enumerate(rows):
        for j in range(n):
            cell = t.cell(i, j)
            cell.text = ""
            runs(cell.paragraphs[0], row[j] if j < len(row) else "")
            for r in cell.paragraphs[0].runs:
                r.font.size = DPt(9)
                if i == 0:
                    r.bold = True
    doc.add_paragraph()


def add_markdown(doc, text: str) -> None:
    lines, i, para = text.splitlines(), 0, []

    def flush():
        if para:
            p = doc.add_paragraph()
            runs(p, " ".join(para))
            para.clear()

    while i < len(lines):
        ln = lines[i]
        if ln.startswith("|"):
            flush()
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append(lines[i])
                i += 1
            add_table(doc, block)
            continue
        if m := re.match(r"(#{1,4})\s+(.*)", ln):
            flush()
            doc.add_heading(m.group(2).replace("`", ""), level=len(m.group(1)))
        elif m := re.match(r"\s*[-*]\s+(.*)", ln):
            flush()
            runs(doc.add_paragraph(style="List Bullet"), m.group(1))
        elif m := re.match(r"\s*(\d+)\.\s+(.*)", ln):          # keep the source numbers (Word's auto list would run on across chapters)
            flush()
            p = doc.add_paragraph()
            p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Cm(1.0), Cm(-0.6)
            runs(p, f"{m.group(1)}.\t{m.group(2)}")
        elif ln.startswith(">"):
            flush()
            p = doc.add_paragraph()
            runs(p, ln.lstrip("> "))
            p.paragraph_format.left_indent = Cm(0.8)
        elif not ln.strip():
            flush()
        else:
            para.append(ln.strip())
        i += 1
    flush()


def page_number(section) -> None:
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    for tag, val in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText")
            el.text = val
        r._r.append(el)


def build_docx(out: Path) -> None:
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name, st.font.size = "Times New Roman", DPt(12)
    st.paragraph_format.line_spacing, st.paragraph_format.space_after = 1.3, DPt(8)
    for lv, size in ((1, 16), (2, 14), (3, 12)):
        h = doc.styles[f"Heading {lv}"]
        h.font.name, h.font.size, h.font.color.rgb = "Times New Roman", DPt(size), DRGB(0x0B, 0x3C, 0x5D)
    s = doc.sections[0]
    s.page_height, s.page_width, s.left_margin, s.right_margin = Cm(29.7), Cm(21), Cm(3.0), Cm(2.5)
    page_number(s)
    for text, size, bold, gap in ((TITLE, 20, True, 36), ("A thesis submitted in partial fulfilment of the requirements for the degree of\nMaster of Technology in [programme]", 13, False, 24),
                                  ("by\n[Your name]\n[Registration number]", 14, True, 24), ("Under the guidance of\n[Guide's name and designation]", 13, False, 24),
                                  ("[Department]\n[College / University]\n[Month and year]", 13, False, 0)):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(text)
        r.font.size, r.bold = DPt(size), bold
        p.paragraph_format.space_after = DPt(gap)
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    doc.add_heading("Declaration", level=1)
    doc.add_paragraph("I declare that this thesis is my own work carried out under the guidance named above, that sources are acknowledged, and that it has not been submitted "
                      "elsewhere for a degree. [Check this wording against your university's form, and state any AI assistance as your university requires.]")
    doc.add_paragraph("Signature: ____________________        Date: ____________")
    doc.add_heading("Acknowledgements", level=1)
    doc.add_paragraph("[Write your own acknowledgements. Include the Fish Welfare Initiative as the provider of the pond data.]")
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    n_fig = 0
    for name in ORDER:
        text = re.sub(r"(?m)^(#.*?)\s*\(draft[^)]*\)", r"\1", (T / name).read_text(encoding="utf-8"))          # drop "(draft ...)" from headings
        add_markdown(doc, text)
        for fig, cap in FIGS.get(name, []):
            n_fig += 1
            doc.add_picture(str(T / "figures" / fig), width=Cm(15.2))
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(f"Figure {n_fig}. {cap}")
            r.italic, r.font.size = True, DPt(10)
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    doc.add_heading("Appendix A: Claims the evidence does and does not support", level=1)
    add_markdown(doc, "\n".join((T / "claims_table.md").read_text(encoding="utf-8").splitlines()[1:]))
    doc.save(out)


# --------------------------------------------------------------------------------------------------------- slides
NAVY, TEAL, GREY, WHITE = RGBColor(0x0B, 0x3C, 0x5D), RGBColor(0x0B, 0x6E, 0x6E), RGBColor(0x55, 0x67, 0x6D), RGBColor(0xFF, 0xFF, 0xFF)


def slide(prs, title: str, bullets: list[str] | None = None, picture: str | None = None, table: list[list[str]] | None = None, note: str | None = None):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bar = s.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    tf = bar.text_frame
    tf.margin_left, tf.word_wrap = Inches(0.5), True
    tf.paragraphs[0].text, tf.paragraphs[0].alignment = title, 1
    tf.paragraphs[0].font.size, tf.paragraphs[0].font.color.rgb, tf.paragraphs[0].font.bold = Pt(28), WHITE, True
    if bullets:
        box = s.shapes.add_textbox(Inches(0.6), Inches(1.35), Inches(12.1), Inches(5.6))
        f = box.text_frame
        f.word_wrap = True
        for i, b in enumerate(bullets):
            p = f.paragraphs[0] if i == 0 else f.add_paragraph()
            p.text = "•  " + b
            p.font.size, p.font.color.rgb = Pt(22), RGBColor(0x17, 0x26, 0x2B)
            p.space_after = Pt(14)
    if table:
        rows, cols = len(table), len(table[0])
        g = s.shapes.add_table(rows, cols, Inches(0.6), Inches(1.4), Inches(12.1), Inches(0.5 * rows)).table
        for i, row in enumerate(table):
            for j, val in enumerate(row):
                c = g.cell(i, j)
                c.text = val
                c.text_frame.paragraphs[0].font.size = Pt(18)
                c.text_frame.paragraphs[0].font.bold = i == 0
    if picture:
        pic = s.shapes.add_picture(str(T / "figures" / picture), Inches(0.5), Inches(1.35), width=Inches(12.3))
        max_h = Inches(5.2)
        if pic.height > max_h:
            ratio = max_h / pic.height
            pic.width, pic.height = Emu(int(pic.width * ratio)), Emu(int(max_h))
            pic.left = Emu(int((prs.slide_width - pic.width) / 2))
    if note:
        s.notes_slide.notes_text_frame.text = note
    return s


def build_pptx(out: Path) -> None:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    slide(prs, "Explainable AI for pond water quality", [TITLE, "[Your name]  |  Guide: [name]", "[College]  |  M.Tech viva, [date]"],
          note="Introduce yourself and state the title.")
    slide(prs, "The problem", ["Low oxygen can kill fish; it usually falls at night", "In our development ponds, 13% of readings were below 2 mg/L",
                               "Forecast claims are often inflated: leakage, no simple baselines, only the best result reported"],
          note="Say why early warning matters and why honest testing matters.")
    slide(prs, "Research questions", ["Do models beat 'same as now' and 'same time yesterday' on ponds never seen?", "Does data-quality information help?",
                                      "Can forecasts carry honest ranges?", "Can a low-oxygen warning beat simple rules?",
                                      "Can the explanations be trusted?", "Does the method work on a second dataset?"])
    slide(prs, "Data", ["Fish Welfare Initiative: 17 ponds, 15-minute readings, Nov 2025 to Jan 2026, Eluru (licence unclear)",
                        "Zeros and impossible values masked; nothing filled in", "Features use only past readings (tested on the real tables)",
                        "Second dataset: 5 salt-marsh ponds, USA, 13 months (a very different environment)"])
    slide(prs, "How we stopped ourselves cheating", ["Fixed calendar split with a 12-hour gap; 4 ponds sealed", "Success rules written before each experiment",
                                                     "Two simple baselines in every table", "The sealed test was run once, with the rules committed first"],
          note="This is the main contribution; spend time here.")
    slide(prs, "Method", ["LightGBM learns a correction to a simple guess (same as now, or same time yesterday)", "Conformal ranges calibrated on other ponds",
                          "Low-oxygen probability, judged against three simple rules", "TreeSHAP explanations, then tested for stability and faithfulness"])
    slide(prs, "Sealed final test: forecasts", picture="fig1_final_test_forecasts.png",
          note="Passed: oxygen 15 min and 1 h, temperature 1 h. Failed: both 6 h cells, where yesterday is as good or better.")
    slide(prs, "Sealed final test: ranges", picture="fig2_final_test_ranges.png", note="Never below target, but wider than needed: the test days were calmer.")
    slide(prs, "Low-oxygen warning: a ranking, not an alarm", picture="fig3_final_test_alert.png",
          note="Ranks risk well. But percentages were too high and at the High chance level there was a false alarm on 98% of pond-days.")
    slide(prs, "Can we trust the explanations?", ["9 of 11 passed four tests: seeds, pond groups, time, and removing inputs",
                                                  "All three low-oxygen explanations passed", "Short range: latest reading and time of day",
                                                  "6 hours: the pond's own daily pattern", "SHAP describes the model, not the cause"])
    slide(prs, "Does it work elsewhere?", table=[["", "Eluru farm ponds", "Salt-marsh ponds"], ["Oxygen", "helps at short range", "does not help"],
                                                 ["pH", "does not help", "does not help"], ["Temperature", "helps at 1 h", "helps at all three distances"],
                                                 ["Verdict", "", "method transfers weakly"]])
    slide(prs, "The app", ["Paste readings; get forecasts, ranges, a warning and reasons in plain words", "Refuses when readings are stuck, sparse or unlike its training data",
                           "Its numbers match the research code exactly (a real mismatch was found and fixed)", "Research demonstration: not deployed, not a safety device"])
    slide(prs, "Limits", ["One region, one cool season, few ponds; final test about ten days", "No aerator, feeding or weather data",
                          "The two 6-hour cells switched to the simple guess were not re-tested", "Related-work review still has sources to read"])
    slide(prs, "Conclusion", ["The honest question is what a model adds over simple guesses", "Real but modest gain at short range; none at 6 hours",
                              "Rules fixed in advance and a sealed test prevent over-claiming", "Next: more seasons and farms, a live shadow trial, a better alert"])
    slide(prs, "Thank you", ["Questions?"])
    prs.save(out)


if __name__ == "__main__":
    build_docx(T / "Thesis_draft.docx")
    build_pptx(T / "Viva_slides.pptx")
    print("built", (T / "Thesis_draft.docx").stat().st_size, (T / "Viva_slides.pptx").stat().st_size)
