"""Finalize a pandoc .docx with Word (COM): table borders, update TOC / list of figures / page fields, export PDF."""
import sys
import os
import win32com.client as win32

docx_path = os.path.abspath(sys.argv[1])
pdf_path = os.path.abspath(sys.argv[2])
word = win32.DispatchEx('Word.Application')
word.Visible = False
word.DisplayAlerts = 0
doc = word.Documents.Open(docx_path)
try:
    for t in doc.Tables:
        t.Borders.Enable = True
        t.Range.Font.Size = 9
        t.Rows(1).Range.Font.Bold = True
        t.Rows(1).Shading.BackgroundPatternColor = 0xF2E5DC  # light blue (BGR)
        t.AutoFitBehavior(2)  # wdAutoFitWindow
        t.Rows.AllowBreakAcrossPages = True
    for s in doc.InlineShapes:
        max_w = 17.0 * 28.35  # 17 cm in points
        if s.Width > max_w:
            ratio = max_w / s.Width
            s.Width = max_w
            s.Height = s.Height * ratio
    doc.Fields.Update()
    for toc in doc.TablesOfContents:
        toc.Update()
    doc.Fields.Update()
    doc.Save()
    doc.ExportAsFixedFormat(pdf_path, 17, False, 0, 0, 0, 0, 0, True, True, 1)  # wdExportFormatPDF, bookmarks
    print('pages:', doc.ComputeStatistics(2))  # wdStatisticPages
finally:
    doc.Close(False)
    word.Quit()
print('pdf ok', pdf_path)
