# Font-loading verification — prove the OTF is really used (CRS lo v7, 2026-09-17)

Session trigger: Ulkhad asked to *confirm* the overlays use Gotham Bold/Medium everywhere. The CSS said 700/500, but CSS declarations prove nothing — Chrome silently falls back to Calibri when an OTF path is wrong, with zero lint or console errors. This is the verified 3-level recipe.

## Level 1 — files + declarations (fast, necessary but not sufficient)

```bash
ls assets/fonts/            # real OTF names must match the @font-face src exactly
# comp check:
grep -oE '#(kick|hero|lab)\{[^}]*\}' compositions/xxx.html | grep -oE '#[a-z]+|font-weight:[0-9]+'
# expected: kick 700, hero 700, lab 500
# count applied weights only: grep -c "font-weight:400" — a lone 400 in the @font-face declaration line is fine (Book face unused)
```

## Level 2 — document.fonts.check() (self-contained probe)

```html
<!-- _fontprobe.html at project root; same @font-face rules as the comp -->
<style>
@font-face{font-family:Gotham;src:url(assets/fonts/Gotham-Bold.otf);font-weight:700;}
@font-face{font-family:Gotham;src:url(assets/fonts/Gotham-Medium.otf);font-weight:500;}
</style>
<script>
window.onload = function(){ document.fonts.ready.then(function(){
  document.title = JSON.stringify({
    kick700: document.fonts.check("700 20px Gotham"),
    med500:  document.fonts.check("500 20px Gotham"),
    book400: document.fonts.check("400 20px Gotham")
  });
});};
</script>
```

```bash
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu \
  --allow-file-access-from-files --virtual-time-budget=8000 --dump-dom \
  "file:///C:/Users/<user>/AppData/Local/Temp/_fontprobe.html" 2>/dev/null | grep -o '<title>[^<]*</title>'
# → {"kick700":true,"med500":true,"book400":true} = the three faces load from assets/fonts/
```

## Level 3 — pixel contrast on REAL renders (decisive proof)

Render control variants, extract t≈3 s frames, measure ink with PIL+numpy:

```python
from PIL import Image
import numpy as np
def dark_extent(path, y0, y1, thr=120):
    im = np.array(Image.open(path).convert('L')).astype(int)
    band = im[y0:y1]; m = band < thr
    cols = np.where(m.any(axis=0))[0]
    if len(cols)==0: return None
    return (int(cols.min()), int(cols.max()), int(cols.max()-cols.min()+1), int(m.sum()))
```

### Variant A — broken OTF paths (guaranteed fallback)
```bash
python - <<'EOF'
h = open('compositions/lo-personnes-v5glass.html', encoding='utf-8').read()
h2 = (h.replace('Gotham-Bold.otf','NOEXIST-Bold.otf')
       .replace('Gotham-Medium.otf','NOEXIST-Medium.otf')
       .replace('Gotham Book.otf','NOEXIST-Book.otf')
       .replace('lo-personnes-v5glass','lo-personnes-fontprobe'))
open('compositions/lo-personnes-fontprobe.html','w',encoding='utf-8').write(h2)
EOF
# render both: real + fallback, then measure label band
```

### Variant B — forced weights
```bash
# hero 700→400 (proves hero is Bold): replace 'font-weight:700;font-size:150px' → 400, and 'font-weight:700;font-size:28px' → 400
# label 500→700 (proves label is Medium): replace 'font-weight:500;font-size:44px' → 700
# remember to also rename the data-composition-id so the cid registry stays unique
```

## Measured numbers (CRS lo1-personnes, t=3 s, label band y460-580, hero band y220-430)

| Render | Label width | Hero ink px | Reading |
|---|---|---|---|
| Real v7 (Gotham Bold hero / Medium label) | **496** | **7016** | loaded, bold hero |
| Fallback (OTF broken → Calibri) | **515** | — | OTF NOT loaded = different widths |
| Hero forced 400 (Book) | — | **5880** | 7016 ≠ 5880 → real hero was Bold (thicker) |
| Label forced 700 (Bold) | **515** | — | 496 ≠ 515 → real label was Medium (narrower) |

Cleanup after the proof: delete the probe comps + control renders (they are test artifacts, never deliver them).

## Pitfall — hyperframes preview is a SPA shell, don't iframe-sniff it

`npx hyperframes preview --background --port N` serves the Studio SPA on EVERY path, including `http://localhost:N/compositions/xxx.html` (200 + SPA html, not the comp). An iframe probe on the preview (`contentDocument`, `document.fonts`) fails with null/ERR/CORS/timing-out. Proof method of choice = Level-3 pixel contrast on `npx hyperframes render` outputs (the render path resolves `assets/` correctly, which the raw file:// harness does not for media/fonts inside `compositions/`).
