# Precision Checklist — Lower Thirds & Overlays

Use this when iterating between PIL output and reference image.

## Before Finalizing

- [ ] Text fully visible (no clipping at edges or bottom)
- [ ] Font sizes match hierarchy: **name > title**, name ~52px, title ~22px for 1920x1080
- [ ] Gradient is smooth (per-pixel, not blocky)
- [ ] All portraits in batch use **identical** colors, sizing, positioning
- [ ] Brand colors match reference hex (use `vision_analyze` to compare)
- [ ] Background matches reference (white vs dark — DO NOT assume)
- [ ] Accent elements present: horizontal line + vertical bar + banner + gradient
- [ ] No header labels (PORTRAIT, etc.) unless reference has them
- [ ] `python` used, not `python3` (Windows 3.11.x)

## When User Says "Non"

Common rejection reasons → fixes:

| User says | Check | Fix |
|-----------|-------|-----|
| "Grossier" | Used AI `image_generate` | Switch to PIL script |
| "Débordement" | Text too large for banner | Measure `textbbox`, reduce font -16px |
| "Erreur de taille" | Banner height wrong | Reduce banner_h by 20% |
| "Problème de couleur" | Wrong hex values | Vision-compare with reference, extract exact RGB |
| "Pas identical" | Multiple styles in batch | Single function, loop over config |
| "Le fond est bleu" | Assumed dark background | Match reference's actual background color |
| "Portrait label" | Extra text not in reference | Remove label line |

## Verification Pattern

```
generate → vision_analyze(generated, question="compare with reference") 
→ identify 1-2 issues → fix → regenerate
```

Maximum 3 iterations. If not perfect by then, show both images side-by-side and ask user what specifically to adjust.
