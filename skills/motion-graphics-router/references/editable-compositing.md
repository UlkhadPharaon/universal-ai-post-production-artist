# Editable compositing and kinetic titles

Use this for native motion-graphics projects a filmmaker will open and refine, or for adding typography to approved procedural shots. This recipe covers tested building blocks, not a guarantee of full-shot fidelity or a finalized style system.

## 1. Define the edit boundary and preserve the baseline

- Keep the accepted master, scene sources, assets and camera/transition logic untouched. Copy the editable sources into a revision and record the approved baseline hashes if preservation is a deliverable.
- Keep one engine responsible for coupled camera, depth, occlusion and transition geometry. In an approved hybrid, render a clean plate from a source copy that disables only superseded editorial text; keep the editable scene source beside the compositor project. In a native-only build, use a proven procedural shot as a visual and timing reference, never as composited picture. Keep original or explicitly reconstructed printed material distinct from editable editorial titles.
- For paper-bound type, project a baseline origin and a second point on the baseline through the plate camera at the same frame indices. The difference gives angle and projected scale for the native text transform. Verify alignment at the beginning, middle and end of the hold. A 2D similarity transform is not perspective warping or physical occlusion; use a separate matte or change placement if a foreground object crosses the text.

## 2. Build and probe native type

- Design the final readable frame first. Map each title to the narrative beat: a name can rise through a baseline window; a printed evidence line can reveal by word and travel with the page; an emphatic title can tighten its tracking; a two-line chapter heading can hand off from words to characters. Give each a readable hold, and clear the frame for a shape-match transition when type would compete with it.
- Keep each word or line as shaped Source Text; do not create one layer per letter. Set paragraph justification explicitly and inspect `sourceRectAtTime` and full-size pixels, because the default alignment can move a title outside the frame even when its position appears safe.
- In EffectCraft JSX, add `ADBE Text Animator` to `ADBE Text Animators`, then explicitly add `ADBE Text Selector` to `ADBE Text Selectors`. Resolve the Advanced group by inspecting its actual name/match name (`Advanced` / `advanced` in the tested build). Drive `ADBE Text Percent Offset` with eased keys and use `Based On` to switch between characters excluding spaces and words. Add position, rotation, opacity, tracking or blur only where each changes the reading. A named mask can constrain a baseline without splitting glyphs. Use `effectcraft-cli --project <copy.ecproj> props <comp> <layer> --flat --json` to read back the selector keys and animator properties; this does not prove their visual effect.
- Set the selector’s initial value, key a hold before the first visible reveal, and use entrance opacity as a guard where necessary. Render the first drawable frame, early and middle reveal, settled hold and exit. Compare the same title crop to the clean plate to catch pre-key flashes, then visually check accents, spacing, clipped ascenders/descenders, duplicate ink and timing. Property declarations alone do not validate rendering.

## 2b. Separate a generated plate into independent layers

A generated plate with type composited over it is the exact regression this recipe prevents.
Cut the plate instead of using it whole:

1. Order the stage objects on a **flat solid backdrop** in one horizontal row, evenly spaced,
   non-touching, with their shadows falling on the backdrop — that flat field is the key colour.
   Read the background from the mean of the four corners, never from a guessed hex value.
2. Key it in PIL (`ImageChops.difference` → `point` threshold → `MaxFilter(3)` then
   `MinFilter(7)` as starting values) and run connected components. Set the area cutoff for
   the smallest intended prop; a blanket threshold can silently discard thin cables or hardware.
3. Crop each region to its own RGBA PNG and record `bbox_px`, size and pixel count. This
   documents extraction only; prove assembly with same-camera isolated renders and intentional
   motion in the composite, as described in `shortform-motion-system` → Multiplane editorial scenes.
4. **The backdrop's painted shadows die with the key**; rebuild contact shadows in the render
   engine as the procedural scenes do, or a keyed shadow reads as a sticker edge.
5. Prove parallax before building the shot: displace the camera on one axis, freeze
   orientation, and measure every layer's shift. Record the numbers in the handoff — a
   foreground that does not measurably out-move the support is decoration, not depth.
6. **Persist the layer diagnostic as JSON beside the assets.** A diagnostic printed to the
   terminal is unrecoverable once the turn ends, and "I measured 3 layers" is not a deliverable.
7. **Audit your own styleframes before the handover and fail the weak ones.** A frame that is a
   single photographic plate with an overlay on it is the regression this recipe exists to
   prevent. Mark those as stages to re-separate, label every frame's asset status
   (reconstruction / concept / illustration) in the inventory, and never present the whole set
   to the user as approved.

## 3. Construct and probe a native spatial handoff

1. Use separate photographic cutouts for material-critical props; use native editable shapes for technical lines, diagrams and geometry. For a transparent framed opening, key the hole in the photographic gasket, put the subject and contact shadow behind it, and parent the gasket, masked translucent tint and highlight to one 3D null. Apply a native alpha matte and restrained Gaussian blur to the reflection so it stays inside the pane. Key the pane seating, camera reveal and explanatory graphics separately; an opacity treatment is not physical refraction.
2. When joining precomps, animate one opaque material edge across both on the parent timeline. Make it cover all pixels that would disclose the composition swap at the cut frame, then continue its established screen direction and velocity into the new space. Give the edge a narrative counterpart on both sides; a generic full-frame wipe merely hides a cut without conveying continuity. Check for flash, exposed corner, and clipped current title in consecutive frames across the cut; check the approach and release at playback speed separately.
3. Build a disposable copy with `effectcraft-cli --empty script <builder.jsx> --save-as <probe.ecproj> --json`. Check the saved cameras, keys and matte through MCP `get_comp` / `get_layer` or CLI `props`; check media with `exec footage.check --params '{"wait":true}'`. Render selected frame numbers via `render-frame --comp <name> --frame <n> --max-side <px> --out <frame.png>`. If GPU frame probing stalls, test that small frame without `--gpu`; never imply CPU preview verifies GPU export. For a long render, preserve and count consecutive lossless PNGs before encoding so a post-render QC error does not force a rerender. Verify the exact project title in the GUI, not just the launch command.

## 4. Approve, hand off and verify

- Apply the router’s shot-stills gate. On approval, replace held plates with the continuous source at the exact frame rate and time origin; inspect consecutive frames across reveals and seams. On same-audio comparisons, stream-copy the guide and verify the audio packet hash, stream start and duration rather than trusting a re-encode. Keep guide and publication mix requirements separate.
- Organize named precomps, editable source layers, cameras/mattes where native, media and markers. Do a desktop save to a distinct copy, reopen it with CLI, patch a different property, save again and verify both edits survived. Put the original in the package separately. Collect footage, move the collected folder out of its original location and reopen/check it before claiming portability. Check fonts separately; they are not collected footage. Verify the exact project file in the desktop window title when asked to open it for audit.
- For an engine benchmark, repeat identical frame windows and record the backend actually selected in each log (`--gpu` is a request, not evidence). Match raster, frame count and intermediate format; time composition-to-PNG separately from final encoding, and distinguish process-tree metrics from machine-wide GPU telemetry. Do not treat a small hybrid overlay proof as a whole-pipeline benchmark, or tool-count/script-size proxies as token measurements.
