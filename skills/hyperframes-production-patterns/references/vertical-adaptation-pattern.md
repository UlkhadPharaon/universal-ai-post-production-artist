# Vertical 9:16 Adaptation from Horizontal 16:9 — Pattern

When a horizontal (16:9) end-card/credits composition needs a vertical (9:16) variant for TikTok/Reels/Shorts, do NOT simply crop — rebuild the layout for the new aspect ratio.

## Transformation Rules (from CRS BF4318 carte_fin_logos_partenaires)

| Horizontal (1920×1080) | Vertical (1080×1920) | Rationale |
|------------------------|----------------------|-----------|
| Canvas: 1920×1080 | Canvas: 1080×1920 | Swap W/H |
| Left accent bar: 14px wide | Left accent bar: 8px wide | Proportional to width |
| Headline: 96px | Headline: 64px | Fits narrower width |
| Partner text: 44px, single-line | Partner text: 32px, `max-width:900px`, wraps | Text must breathe |
| Accent line: 320×5px | Accent line: 200×4px | Scale down |
| Logo rail: horizontal conveyor (left→right) | Logo rail: vertical conveyor (bottom→top) | Natural scroll direction |
| Slot: 222×190px, 7 across | Slot: 1080×180px, 6 stacked | Full-width cards, vertical stack |
| CRS logo max: 340×163px | CRS logo max: 400×150px | Hero gets more space vertically |
| Other logos max: 170×118px | Other logos max: 220×130px | Larger on vertical cards |
| Travel: X axis (1920+150 → slotLeft) | Travel: Y axis (1920+150 → slotTop) | Axis swap |
| `ROW_LEFT = 229` (centered 6) | `COL_TOP = 200` (centered 6) | Recenter formula |
| `SLOT_W = 248` (horizontal pitch) | `SLOT_H = 220` (vertical pitch) | Pitch swap |

## Animation Adaptation

**Horizontal (conveyor — all move together):**
```javascript
const SLOT_W = 248;
const ROW_LEFT = 229;
const slotLeft = (i) => ROW_LEFT + i * SLOT_W;
const startXOf = (i) => 1920 + 150 + (5 - i) * SLOT_W;
gsap.set(logoEls, { x: startXOf(i), y: 0, opacity: 0, scale: 0.72 });
// Single continuous travel tween per logo
```

**Vertical (sequential — one after another):**
```javascript
const SLOT_H = 220;
const COL_TOP = 200;
const slotTop = (i) => COL_TOP + i * SLOT_H;
const START_Y = 1920 + 150;
gsap.set(logoEls, { x: 0, y: START_Y, opacity: 0, scale: 0.85 });
logoEls.forEach((el, i) => {
  const endY = slotTop(i);
  const logoStart = LOGOS_START + i * STAGGER_GAP;
  tl.to(el, { y: endY, duration: SLIDE_DUR, ease: "power2.out" }, logoStart);
  tl.to(el, { opacity: 1, scale: 1, duration: FADE_DUR, ease: "power1.out" }, logoStart + 0.10);
});
```

## Composition File Strategy

Keep **separate composition files**:
- `compositions/carte_fin_logos_partenaires.html` — horizontal (16:9)
- `compositions/carte_fin_logos_partenaires_vertical.html` — vertical (9:16)

Both reference the **same assets** in `assets/logos/final/` and `assets/fonts/`. No duplication.

## Render Commands

```bash
# Horizontal
npx hyperframes render . -c compositions/carte_fin_logos_partenaires.html \
  -o renders/carte_fin_logos_partenaires.mp4 --quality high

# Vertical
npx hyperframes render . -c compositions/carte_fin_logos_partenaires_vertical.html \
  -o renders/carte_fin_logos_partenaires_vertical.mp4 --quality high
```

## QC Checklist for Vertical Variant

- [ ] Aspect ratio 9:16 confirmed (`ffprobe` → `display_aspect_ratio=9:16`)
- [ ] Text wraps correctly (partner tagline on 2 lines max)
- [ ] Logos stack without overlap (check rest frame at t=7s)
- [ ] Vertical conveyor motion reads as smooth bottom→top
- [ ] Pulse animation (scale 1.05) still works on vertical stack
- [ ] Exit fade at 11.2s cleans all elements
- [ ] File size reasonable for social (< 5 MB for 11.8s @ 1080p)

## When to Use This Pattern

- Any end-card / partner logo wall / credits sequence needing social cuts
- Lower-third packs that need story/reel versions
- Chapter cards that appear in both landscape and portrait deliverables

## Anti-Patterns to Avoid

- ❌ CSS `transform: rotate(90deg)` on horizontal comp — breaks layout, text, motion
- ❌ Single comp with `data-composition-variables` for aspect ratio — HyperFrames doesn't support responsive layout switching
- ❌ Cropping horizontal render with ffmpeg — loses safe zones, text gets cut
- ✅ Separate comps, shared assets, adapted layout + motion logic