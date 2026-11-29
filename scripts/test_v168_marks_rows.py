"""v168: Your marks rows use the simple card layout with toggles and levels."""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent
app = (R / 'js/app.js').read_text(encoding='utf-8')
css = (R / 'css/mzansi_polish.css').read_text(encoding='utf-8')
ok = True
for needle in ['mz-subrow', 'data-toggle-hl', 'data-toggle-lo', 'aria-pressed', 'mz-markbox', 'Below 40%: needed to pass']:
    if needle not in app:
        print('FAIL app.js missing', needle); ok = False
for needle in ['.mz-subrow', '.mz-tog', '.mz-markbox', '.mz-del']:
    if needle not in css:
        print('FAIL css missing', needle); ok = False
print('PASS v168 marks rows' if ok else 'FAILED'); sys.exit(0 if ok else 1)
