"""Build the Word reference document used by pandoc: fonts, heading colours, margins, footer 'Page X / Y'."""
import sys
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

src, dst = sys.argv[1], sys.argv[2]
doc = Document(src)
styles = doc.styles

normal = styles['Normal']
normal.font.name = 'Calibri'
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
for name in ['Body Text', 'First Paragraph', 'Compact']:
    if name in [s.name for s in styles]:
        st = styles[name]
        st.font.name = 'Calibri'
        st.font.size = Pt(10.5)
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.line_spacing = 1.1

blue = RGBColor(0x1F, 0x38, 0x64)
for lvl, size in [(1, 16), (2, 13), (3, 11.5)]:
    st = styles[f'Heading {lvl}']
    st.font.name = 'Calibri'
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = blue
    st.paragraph_format.space_before = Pt(14 if lvl == 1 else 10)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.keep_with_next = True
styles['Heading 1'].paragraph_format.page_break_before = False

for name in ['Image Caption', 'Table Caption']:
    if name in [s.name for s in styles]:
        st = styles[name]
        st.font.italic = True
        st.font.size = Pt(9.5)
        st.font.color.rgb = RGBColor(0x40, 0x40, 0x40)
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        st.paragraph_format.space_after = Pt(10)
if 'Source Code' in [s.name for s in styles]:
    styles['Source Code'].font.size = Pt(8.5)

sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
sec.left_margin = sec.right_margin = Cm(2.0)
sec.top_margin = Cm(2.0)
sec.bottom_margin = Cm(2.0)


def field(run, instr):
    for t, extra in (('begin', None), (None, instr), ('separate', None), ('end', None)):
        if t:
            el = OxmlElement('w:fldChar')
            el.set(qn('w:fldCharType'), t)
        else:
            el = OxmlElement('w:instrText')
            el.set(qn('xml:space'), 'preserve')
            el.text = f' {extra} '
        run._r.append(el)


footer = sec.footer
p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Chaîne CI/CD GitOps WSO2 APIM — tag 0.6.0    ·    Page ')
r.font.size = Pt(8.5)
r2 = p.add_run()
r2.font.size = Pt(8.5)
field(r2, 'PAGE')
r3 = p.add_run(' / ')
r3.font.size = Pt(8.5)
r4 = p.add_run()
r4.font.size = Pt(8.5)
field(r4, 'NUMPAGES')
doc.save(dst)
print('reference ok')
