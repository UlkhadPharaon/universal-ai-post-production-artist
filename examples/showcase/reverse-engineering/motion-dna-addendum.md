# Motion DNA Addendum — Canva Faceless Kinetic-Type (measured)

Companion to `style-dna.json` (layout/grammar). This addendum covers **how elements move**: entrance animation character, camera motion, transition signatures, prop/shape dynamics, and timing constants. All values measured from the 7 references at frame level (2026-12-09, `review-tmp/motion/`, `motion-analysis/transition-signatures.json`). Frame counts at each source's native fps (ref1/2/3/4/6: 30fps; ref5: 30fps; ref7: 25fps).

---

## A. Element entrance grammar (text)

| Property | Measured range | Evidence |
|---|---|---|
| Stagger between word entrances | **4–8 frames (0.13–0.27s)** | ref6 hook: watch f4→how f12→ROLEX f18 (6–8f); ref2: Time f0→is f8→expensive f12 (4–8f); ref7: You've f2→got f6→the f12→ideas f16 |
| Per-word entrance duration | **4–6 frames (0.13–0.2s)** to settle | ref6 hookbuild strip; ref2 clock strip; ref7 bulb strip ("ideas" f16→f20) |
| Entrance character — narration words | **fade + slight slide (monotonic ease, no bounce)** | ref6 hook: opacity ramp + micro-slide, explicitly no overshoot on text |
| Entrance character — variant (blur-in) | **blur→sharp de-blur on landing** | ref7 "ideas" blurry f16→sharp f18–20; ref2 words blur-to-crisp ~4f |
| Entrance character — variant (char-level) | **letter-by-letter left-to-right reveal** | ref3 ribbon zone: "yo"→"you"→"you a"→"you ar"→"you are" (f568–f578) |
| Keyword entrances | **scale-pop with back-out overshoot** (peak ~1.05, settle ~0.2s later) | ref6 ROLEX slight scale build; ref7 prop pop; ref1 selection boxes |
| Benefit/list items | **combined word+box scale-pop**, items spaced **~18 frames (0.6s)** apart | ref1: "Faster" box f322, "Sharper" f340 |
| Body/caption lines | fade-in last, word-stagger ~6f | ref1 caption: decisions f136→every f148→single f160→day f166 |

**Rule:** text never bounces; props and boxes do (back.out overshoot). Two dialects of text entrance: clean fade+slide (ref6/ref2 luxury-smooth) vs blur-to-sharp (ref7/ref1 punchy). Char-level reveal is a rare accent device (ref3 only).

## B. Camera motion (whole-frame)

| Behavior | Where | Measured |
|---|---|---|
| **Ambient slow push-in + drift** during holds | ref6 scene2 (f100→f135), ref4 held scenes (f135→f185) | whole-frame ghosting: grid dots doubled, composition zooms a few % + slight lateral drift over ~1.7s; no rotation |
| **Ken Burns on imagery** | ref4 photo reveal (f436→f460) | tight crop → wide group shot → re-frame; slow zoom-out/pan on the photo layer |
| **Global drift settle at start** | ref7 hook (f0→f12) | layout shifts left + scales up a touch, then static f12–f20 |
| **Whole-frame zoom/tilt AS scene transition** | ref2 (f28→f32) | composition zooms out + tilts over ~4 frames to carry into next idea — camera move replaces the cut |
| **Locked camera** (element motion only) | ref1 stats+benefits, ref2 hourglass scene, ref5 circle scene, ref6 scene4 | ghost diffs localized; backgrounds pixel-static |
| **Static canvas** | ref1/ref3 grid, ref5 gradient, ref6 bg | dot-grid/gradient never moves; all motion is foreground |

**Rule:** the family alternates between *locked camera + element motion* (most refs) and *ambient camera drift* (luxury refs 6/4 for premium feel). Camera drift is always subtle (few % scale, slow); never shake, never fast. When a scene must feel alive without element changes, add 1–3% push-in over the hold.

## C. Transition motion signatures (quantified from frame-metrics + sharpness)

| Transition | Signature | Measured span | Evidence |
|---|---|---|---|
| **Hard cut** | 1-frame RGB delta spike, no ramp | 1 frame | ref5 all 4 zones (d=29–52); ref7 f80/f122/f239 (d=72–237); ref1 f75 (d=38.9); ref3 f2485 (d=239, cut-to-black); ref4 f894 (d=154) |
| **Blur whip (zoom/rotational/diagonal)** | sharpness drops ~34% edge-energy over ~4f to peak, recovers over ~7f; RGB delta spikes only at peak frame | **4f in + 7f out ≈ 0.37s total** | ref6 f84–96 sharpness profile (2.23→1.48→1.84); ref6 zones all "fast-ramp" span 4f |
| **Blur pulse (hidden swap)** | gradual blur in/out ~8f each way; content swap happens at max blur (invisible to RGB delta) | ~10f ramp, swap at trough | ref5 f58–72: sharpness 3.35→2.11 (f66)→2.36; the 1-frame spike at f66 IS the masked cut |
| **Particle wipe (money)** | themed particles tumble diagonally, motion-blurred, OCCLUDE static content (scene unchanged behind) | crossing **12–14f ≈ 0.45s**, upper-right→lower-left | ref6 f145–159 strip |
| **Iris circle wipe** | TWO-PHASE: black dot covers center in ~2f → next card emerges from black over ~6f | cover 2f + emerge 6f ≈ 0.27s | ref7 iris1 luma: 194.5→2.7 (f317–318)→72.5 settle (f324); iris2: cover 1–2f then text fades up on black |
| **Shape ribbon wipe** | path draw-on + fast slide, strong directional blur, scale overshoot at apex (~2f past rest) then exits | **~15f ≈ 0.5s** visible | ref3 f560–574 (bottom→upper-left→off-top) |
| **Cross-dissolve (end card)** | outgoing fades in place ~8f (no positional move); wordmark fades in ~6f overlapping dissolve tail; static hold ≥0.8s | out 8f / in 6f / hold 16f+ | ref6 f286–319 strip |
| **Light↔dark binary flip** | instant state swap; content builds 0.1–0.6s after the cut | 1f swap | ref7 cut-1/2/3 (verified), ref4 statement beats |
| **Scramble/settle (ref4 f126)** | long asymmetric ramp (in 6f / out 20f, d=75) | 27f ≈ 0.9s | ref4 zone analysis |
| **Slow dissolve (ref4 f620–627)** | symmetric 20f in / 20f out ramp — the family's slowest transition | 41f ≈ 1.4s | ref4 zone analysis |
| **Continuous-scene (ref2)** | no transitions at all; idea changes carried by element swaps + the zoom/tilt camera move | n/a | ref2 zero candidates |

**Rule (mode lock, quantified):** Mode A pieces use blur whips of 0.2–0.4s + optional particle occlusion + cross-dissolves for endings; Mode B pieces use 1-frame hard cuts + 3–8f wipe accents (iris/ribbon) + binary flips. Never blend dialects within a piece.

## D. Prop & shape motion

| Prop behavior | Measured | Evidence |
|---|---|---|
| **Slide-from-edge (product hero)** | continuous slide ~16f ≈ 0.53s, no fade (opacity constant), tiny settle at rest | ref6 watch f0→f16 |
| **Scale-pop + overshoot (icon prop)** | scale+slide+rotational settle, peak past rest at ~f4–6, settle f8; **0.32s at 25fps**; no alpha ramp | ref7 lightbulb f0→f8 |
| **Grow+rotate+blur-in (stage prop)** | scaleY from zero-height line + continuous clockwise rotation, prop blur-in on top, sharpen over ~4f; total ~16f ≈ 0.53s; spring decel, no visible overshoot in sample | ref5 statue f2→f16 |
| **Draw-on (path/line)** | swoosh grows continuously over 16f+; trend line draws over ~12f; ellipse draws ~0.5–0.8s | ref6 swoosh f8→f24; ref1 zigzag f304–316; ref2 ellipse |
| **Scatter-to-grid assembly** | tiles fade+slide into slots one-by-one over **72–84f ≈ 2.4–2.8s** (slow, luxury pacing); no rotation; near-final size on entry | ref4 f340→f412 |
| **Bar chart growth** | bars grow from baseline over ~12f (short→medium→full saturated) | ref1 f298→f310 |
| **Selection box** | scale-pop from center with slight overshoot; word+box appear together | ref1 f322/f340 |
| **Count-up number** | odometer digit roll, **ease-out** (big early jumps ~12k/6f → tiny late increments), fade-in at start, lands by value-freeze (no scale pulse), glow constant; **30f ≈ 1.0s** for 484→35,000 | ref1 f106–f136 |
| **Rotation (clock hand)** | ~1°/frame ≈ 30°/s clockwise, near-linear with slight ease-out at start | ref2 f0–f28 |
| **Floating elements** | crowns/props fade+float in, subtle independent drift; background stays locked | ref6 scene4 ghost |
| **Element translate+rotate (hero prop hold)** | hourglass translates right + changes tilt over 25f while text stays static | ref2 ghost f55→f80 |
| **Emoji/sticker pop** | small scale pops, no blur | ref7 (overview-level) |

## E. Timing constants table (the "feel" numbers)

| Constant | Value |
|---|---|
| Word stagger | 4–8f (0.13–0.27s) |
| Word entrance to settle | 4–6f (0.13–0.2s) |
| Prop entrance to settle | 8–16f (0.27–0.53s) |
| Blur whip total | ~11f (0.37s): 4f smear-out + 7f resolve-in |
| Particle wipe crossing | 12–14f (0.45s) |
| Iris wipe | 2f cover + 6f emerge |
| Ribbon wipe visible | ~15f (0.5s) |
| End-card cross-dissolve | 8f out / 6f in / hold ≥16f |
| Count-up | ~30f (1.0s), ease-out |
| Benefit item spacing | ~18f (0.6s) |
| Tile assembly (long-form) | 72–84f (2.4–2.8s) |
| Ambient camera drift | 1–3% scale over 1.5–2s holds |
| Hard cut | exactly 1 frame |

## F. Per-reference motion profiles

- **ref6 (anchor, luxury-smooth):** fade+slide text (no blur, no bounce), prop slide-ins 16f, swoosh draw-on, particle occlusion wipes over static content, blur whips 4f+7f at scene changes, ambient whole-frame drift on holds, cross-dissolve end card. Camera: locked on concept scenes, drifting on product scenes.
- **ref7 (punchy):** geometric entrances (scale+slide+overshoot, no fade on props), word blur-to-sharp, global drift settle at start, 1-frame hard cuts, iris wipes 2f+6f, barcode corner mark static.
- **ref2 (continuous):** zero cuts; linear rotation ~1°/f; fade+slide+blur text 4f; whole-frame zoom/tilt as idea-change camera move (4f); hourglass translate+rotate; glow pulses on keywords.
- **ref5 (blur metronome):** blur pulses ~8f in/out mask 1-frame content swaps; grow+rotate+blur-in stage props 16f; locked camera; layout flips as chapter breaks.
- **ref4 (luxury-editorial):** slowest motion — 2.4–2.8s assemblies, 1.4s symmetric dissolves, Ken Burns photo drift, push-in ambient drift on holds, hard cuts for statement flips.
- **ref3 (monochrome long-form):** ribbon wipes 15f with overshoot, char-level text reveals, silhouette slides, 1-frame cut-to-black ending, locked grid canvas.
- **ref1 (explainer):** fade/slide words 4–6f, ease-out count-up 30f, bar growth 12f, trend-line draw-on, selection-box scale-pops with overshoot 18f apart, locked camera on grid, in-place element swaps between beats (no full-frame spikes after f75 except beats' own content changes).

## G. Pilot motion spec (AI agents piece — to apply after direction choice)

- **Mode A pick:** word fade+slide (4–6f settle, 6f stagger); props slide-from-edge or scale-pop+overshoot (8–12f); blur whips 4f+7f; particle wipe themed to topic (e.g., pixel/gear particles, 12f diagonal crossing, occlusion over static content); ambient 2% push-in on holds; end-card cross-dissolve 8f/6f/hold 20f.
- **Mode B pick:** identical entrances; 1-frame hard cuts + binary flips; iris accent (2f+6f) on the payoff; keyword blur-to-sharp; global drift settle on the hook only.
- **Both:** count-up only with Ulkhad-approved numbers (30f ease-out); selection boxes/dashed boxes for benefit stacks (18f spacing, scale-pop+overshoot); glow pulses reserved for payoff; no text bounce ever.

---
*Method notes: transition spans from frame-metrics.csv (threshold 3×baseline); blur depth from FIND_EDGES sharpness profiles (blur is nearly invisible to RGB delta — sharpness is the detector); camera motion from 50%-blend ghost + ×6 diff overlays; entrance timing from labeled consecutive-frame strips read visually. Vision readings were cross-checked against pixel stats where they conflicted (ref1 f75: luma-similar hard cut, not a fade).*