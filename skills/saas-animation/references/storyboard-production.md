# Building the board itself (step 3 of the workflow)

How to produce the storyboard deliverable: frames, layout, capture and QC, for a board the user can approve on sight
and a developer could build from.

## Frames come from the user's real assets, never invented UI

- Compose each frame with PIL: a dark board background, an orange kicker, the headline, the real screenshot
  letterboxed inside a rounded card, and a monospace footer of the key numbers. No external fonts, no external URLs.
- **Measure crops; never eyeball them.** Locate card bounds with connected components (`scipy.ndimage.label` on a
  near-white mask, `ndimage.find_objects` for boxes above an area threshold) or by scanning rows for a known dark
  element. Record the pixel box in the board's asset table so the user can rebuild the frame from source. A guessed
  crop clips a metric, catches a stray card edge, or points an annotation at empty space — all three happened and
  were only visible once measured.
- After any crop change, re-check with one vision pass before shipping: the app's layout moves between builds, so
  a previous session's box is not this build's box.

## Language split

- The board's labels, titles and notes go in the user's language; **on-screen text and VO go in the audience's
  language** (an English-speaking jury gets English lines). Those lines ship inside the video.

## Timing integrity

- Timeline-bar segment widths proportional to duration, and the segments summing to the stated total. One VO line per
  shot at ~2.2 words/sec (see `references/sound-and-music.md`).
- Every shot names its **transition into the next shot** as a concrete shape morph ("the curve becomes the body
  outline"), never a dissolve.
- End card: logo centred by its visible bounding box, the required disclaimer, the URL, and zero camera drift.

## Prompt blocks are part of the board

- For any generated shot, ship a ready-to-paste prompt; for UI shots, ship a "no generation" block naming the exact
  source file and crop. Untreated prompts the user makes by hand will not match the board.
- Ship a plain-text prompt list alongside the HTML so the prompts can be pasted into any tool without the page.

## Self-contained HTML

- System font stack only — the board must render in headless Chrome with no network.
- Copy buttons via `navigator.clipboard`, with a short "copied" confirmation.

## Full-page capture for the screenshot you show

```
chrome --headless=new --disable-gpu --hide-scrollbars --screenshot=out.png \
  --window-size=1440,<height> "file:///C:/path/board.html"
```

`<height>` is the failure point: a too-short window truncates the footer or the last cards and nothing looks wrong
until someone scrolls. Measure the true content height with PIL (rows deviating from the page background colour),
then re-capture or crop to the measured last content row plus margin. Repeat until the bottom clearance is
comfortable, not 1 px.

## QC

- Vision-check the captured board for clipped cards, missing sections and the duration sum. If the vision tool is
  unavailable (spent key, limit), do the programmatic extent check instead and **state what was verified and how** —
  never report a visual QC that did not happen.
- Deliverable shape that works: interactive HTML board + PNG + plain prompt list, and prompts stay the deliverable
  until the user asks for the generations themselves.
