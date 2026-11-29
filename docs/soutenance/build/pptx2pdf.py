"""Export a .pptx to PDF with PowerPoint (COM)."""
import os
import sys
import win32com.client as win32

src, dst = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
app = win32.DispatchEx('PowerPoint.Application')
pres = app.Presentations.Open(src, WithWindow=False)
try:
    pres.SaveAs(dst, 32)  # ppSaveAsPDF
    print('slides:', pres.Slides.Count)
finally:
    pres.Close()
    app.Quit()
print('pdf ok', dst)
