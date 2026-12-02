"""Word action list for the HSEC Coordinator and Health and Safety Manager, from private/actions.json.
NMG style guide: Aptos (Microsoft substitute for Proxima Nova), Navy 083045, Gold 927128, Sand tint F8EED5.
Usage: python -I tools/action_list_docx.py <out.docx>"""
import json
import sys
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / "private" / "actions.json").read_text(encoding="utf-8"))
OUT = Path(sys.argv[1])
LOGO = ROOT / "src" / "nmg-logo.png"
NAVY, GOLD, SAND, GREY, INK = "083045", "927128", "F8EED5", "EDEDE9", "333334"
OWN = D["owners"]

d = Document()
s = d.sections[0]
s.orientation = WD_ORIENT.LANDSCAPE
s.page_width, s.page_height = Cm(29.7), Cm(21)
for side in ("left_margin", "right_margin"):
    setattr(s, side, Cm(1.6))
s.top_margin, s.bottom_margin = Cm(1.4), Cm(1.4)
st = d.styles["Normal"]
st.font.name = "Aptos"
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Aptos")
st.font.size = Pt(10.5)
st.font.color.rgb = RGBColor.from_string(INK)
st.paragraph_format.space_after = Pt(4)
for name, size in (("Heading 1", 15), ("Heading 2", 12)):
    h = d.styles[name]
    h.font.name = "Aptos"
    h.element.rPr.rFonts.set(qn("w:ascii"), "Aptos")
    h.element.rPr.rFonts.set(qn("w:hAnsi"), "Aptos")
    h.font.size = Pt(size)
    h.font.bold = True
    h.font.color.rgb = RGBColor.from_string(NAVY)
    h.paragraph_format.space_before = Pt(12)
    h.paragraph_format.space_after = Pt(4)
    h.paragraph_format.keep_with_next = True


def shade(cell, fill):
    pr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), fill)
    pr.append(sh)


def borders(t):
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "6")
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), "99999A")
        b.append(e)
    t._tbl.tblPr.append(b)


def row_flags(row, header=False):
    pr = row._tr.get_or_add_trPr()
    cs = OxmlElement("w:cantSplit")
    cs.set(qn("w:val"), "true")
    pr.append(cs)
    if header:
        h = OxmlElement("w:tblHeader")
        h.set(qn("w:val"), "true")
        pr.append(h)


def put(cell, text, bold=False, size=9.5, color=None, first=True):
    p = cell.paragraphs[0] if first else cell.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    if color:
        r.font.color.rgb = RGBColor.from_string(color)
    return p


def make_table(widths, header):
    t = d.add_table(rows=1, cols=len(widths))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    borders(t)
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]
        c.width = widths[i]
        put(c, h, bold=True, size=9.5, color="FFFFFF").paragraph_format.keep_with_next = True
        shade(c, NAVY)
    row_flags(t.rows[0], header=True)
    return t


def fmt(iso):
    return date.fromisoformat(iso).strftime("%d %b %Y").lstrip("0")


# ---------- cover block ----------
hdr = d.add_table(rows=1, cols=2)
hdr.autofit = False
c0, c1 = hdr.rows[0].cells
c0.width, c1.width = Cm(20.5), Cm(6)
p = c0.paragraphs[0]
r = p.add_run("MSMS Compliance Action Plan")
r.bold = True
r.font.size = Pt(22)
r.font.color.rgb = RGBColor.from_string(NAVY)
p = c0.add_paragraph()
r = p.add_run("What the HSEC Coordinator and the Health and Safety Manager need to do to make the Crown Prince MSMS fully compliant")
r.font.size = Pt(11.5)
r.font.color.rgb = RGBColor.from_string(GOLD)
p = c0.add_paragraph()
r = p.add_run("Crown Prince Operations  |  Issued 2 December 2026  |  Based on the MSMS self-assessment of 27 November 2026")
r.font.size = Pt(9)
r.font.color.rgb = RGBColor.from_string("99999A")
pl = c1.paragraphs[0]
pl.alignment = WD_ALIGN_PARAGRAPH.RIGHT
pl.add_run().add_picture(str(LOGO), height=Cm(2.4))

d.add_paragraph()
intro = d.add_table(rows=1, cols=1)
borders(intro)
ic = intro.rows[0].cells[0]
ic.width = Cm(26.5)
shade(ic, SAND)
put(ic, "How to use this list", bold=True, size=10.5, color=NAVY)
for line in [
    f"There are {len(D['actions'])} actions in five phases. Each has one owner, a due date and a clear test for when it is done.",
    "Work through the phases in order. Actions inside a phase can run at the same time.",
    "When an action is done, put the evidence in PeopleTray and mark it Complete in the online tracker.",
    "An action is only complete when the evidence in the last column exists. A document that has been written but not approved, published and used does not count.",
    "Where an action needs someone else's sign-off, the owner is responsible for getting it.",
]:
    p = ic.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(1)
    r = p.add_run(line)
    r.font.size = Pt(9.5)

# ---------- workload summary ----------
d.add_heading("Who does what", level=1)
t = make_table([Cm(6.5)] + [Cm(3.6)] * 5 + [Cm(2)], ["Owner"] + [f"Phase {ph['id']}" for ph in D["phases"]] + ["Total"])
for key, name in OWN.items():
    cells = t.add_row().cells
    row_flags(t.rows[-1])
    put(cells[0], name, bold=True)
    shade(cells[0], GREY)
    tot = 0
    for i, ph in enumerate(D["phases"], 1):
        n = sum(1 for a in D["actions"] if a["owner"] == key and a["phase"] == ph["id"])
        tot += n
        put(cells[i], str(n) if n else "-")
    put(cells[6], str(tot), bold=True)
cells = t.add_row().cells
put(cells[0], "Phase due by", bold=True)
shade(cells[0], GREY)
for i, ph in enumerate(D["phases"], 1):
    put(cells[i], f"{ph['name']}\n{fmt(ph['by'])}", size=8.5)
put(cells[6], str(len(D["actions"])), bold=True)

# ---------- phases ----------
W = [Cm(1.3), Cm(3.3), Cm(13.4), Cm(6.0), Cm(2.5)]
for ph in D["phases"]:
    acts = [a for a in D["actions"] if a["phase"] == ph["id"]]
    d.add_heading(f"Phase {ph['id']}: {ph['name']}  (by {fmt(ph['by'])})", level=1)
    if ph["id"] == 5:
        p = d.add_paragraph()
        r = p.add_run("Final step. Publish each document in PeopleTray as soon as it is approved in the phases above. "
                      "This phase is the final sweep: when it is finished, PeopleTray is the only place any MSMS document lives.")
        r.font.size = Pt(10)
        p.paragraph_format.keep_with_next = True
    t = make_table(W, ["No.", "Owner", "What to do", "Done when", "Due"])
    for a in acts:
        cells = t.add_row().cells
        row_flags(t.rows[-1])
        for c, w in zip(cells, W):
            c.width = w
        put(cells[0], a["id"], bold=True)
        put(cells[1], OWN[a["owner"]], bold=True, size=9)
        shade(cells[1], GREY)
        put(cells[2], a["task"], bold=True, size=10, color=NAVY)
        put(cells[2], a["how"], size=9.5, first=False)
        extra = []
        if a.get("signoff"):
            extra.append(f"Sign-off: {a['signoff']}")
        if a["std"]:
            extra.append("Standards: " + ", ".join(a["std"]))
        if extra:
            put(cells[2], "   |   ".join(extra), size=8.5, color="99999A", first=False)
        put(cells[3], a["done"], size=9.5)
        put(cells[4], fmt(a["due"]), bold=True, size=9.5)

p = d.add_paragraph()
p.paragraph_format.space_before = Pt(10)
r = p.add_run("Standards refer to the WorkSafe WA MSMS self-assessment template. The full evidence and gaps are in "
              "MSMS_Self-Assessment_CPO_2026-12-02.docx.")
r.italic = True
r.font.size = Pt(8.5)
r.font.color.rgb = RGBColor.from_string("99999A")

fp = s.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run("New Murchison Gold Limited  |  MSMS Compliance Action Plan  |  Page ")
r.font.size = Pt(8)
r.font.color.rgb = RGBColor.from_string("99999A")
for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
    run = fp.add_run()
    run.font.size = Pt(8)
    if kind:
        f = OxmlElement("w:fldChar")
        f.set(qn("w:fldCharType"), kind)
        run._r.append(f)
    else:
        it = OxmlElement("w:instrText")
        it.set(qn("xml:space"), "preserve")
        it.text = text
        run._r.append(it)

OUT.parent.mkdir(parents=True, exist_ok=True)
d.save(str(OUT))
print("saved", OUT, len(D["actions"]), "actions")
