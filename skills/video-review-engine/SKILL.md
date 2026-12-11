---
name: video-review-engine
description: "Frame-accurate video review page with exportable feedback."
version: 1.0.0
author: jordan
license: MIT
---

# Video review engine

## When to Use

- Delivering any rendered video for client or collaborator review.
- The user wants to review footage image by image, or asks for a review engine.
- A production brief requires timestamped, frame-specific feedback and precise corrections without a full rebuild.

A finished render is only half the delivery. The other half is a review page the client can drive image by image, so corrections arrive as a precise brief (frame + element + instruction) instead of "somewhere in the middle it feels off". The output is one self-contained HTML file that sits BESIDE the video file it reviews.

## The page

- Self-contained HTML (inline CSS/JS, no build, no CDN), saved next to the delivered MP4 and opened with `desktop_preview(action="open", url=...)`. Reference the video by RELATIVE path (`src="name.mp4"`) — never copy, transcode or re-encode the render for review.
- FPS and duration come from the render (ffprobe): derive the total frame count once (`round(dur * fps)`) and expose it in the UI.
- Visual language: the user's standing default is futuristic vector glass-morphism — dark frosted panels, thin luminous borders, one red accent, no page background beyond the gradient wash. Reports and tools are written in French for this user.

## Player contract

- Frame stepping is the point: set `currentTime = frame / fps` after rounding the playhead to a whole frame; buttons for ±1 and ±10 frames, a frame counter (`f 0843 / 1116`) and a timecode (`mm:ss.ff`).
- A custom scrubber (div rail + fill + playhead, pointer events) with one marker per element, coloured by layer kind; hover titles; the marker width encodes the element's duration.
- Playback rates (0.25×-2×), an I/O loop for a segment under scrutiny, and keys: Space, ←/→, Shift+←/→, I, O, F (feedback).
- Flash the frame edge on a manual step so single-frame moves stay visible on a still-heavy piece.

## Element manifest

- Build it from the production timeline: every component with its in/out in seconds, grouped by kind (face / behind-the-head / full-screen / card / text). Clicking seeks to the element and marks it selected; the playhead crossing live-highlights the current element.
- Name elements the way the project source names them (the exact scene/component ids and times from the edit), so a selected element maps to a line in the editable project — that is what makes a later fix a patch instead of a rebuild.
- Include the target's CURRENT parameters in the export (position, size, z, source, word times): the reviewer then asks for a precise change and the fix is a one-line edit.

## Feedback

- "＋ Feedback à cette image" captures the current frame number and timecode, auto-selects the element under the playhead, and offers category (visual bug / pacing / typography / audio / direction / validation), severity and a free note.
- Attach a thumbnail: draw the video into a small canvas (~180×320, JPEG q0.6 ≈ 15-30 KB) — small enough that a hundred notes stay well inside the localStorage budget.
- Notes persist in localStorage under a per-version key; the list sorts by frame, shows the thumbnail, and jumps back to the frame on click. Version selector at the top so a v2 review stacks on v1's notes.
- Exports are the deliverable: JSON (video metadata + full element manifest + every note) and a Markdown table (frame / timecode / element / category / severity / note). That export IS the correction brief for the next iteration.

## Pitfalls

- Canvas capture grabs whatever frame is currently decoded: capture on a paused, seeked frame, not mid-playback.
- Do not put the video in the HTML as base64 — the render is tens of MB; keep the relative reference and the page portable as a folder.
- If the preview pane blocks the local video, the MP4 card still plays standalone; say so in the page (a short note in the specs panel).
- The element manifest doubles as the review checklist — an element with no note after review is a silent approval, so ship the manifest with in/out times visible.
- Export each element WITH its current parameters (kind, x/y/w/r/z, source), not just its name and times: a correction is a patch when the brief quotes the exact values to change, and a rebuild when it only names the element.
- Building a manifest from a plan with embedded word times: strings like `'word@1.23 word2@2.34'` carry the time on the LAST token only — split per line and attach the line's time to every word, or entries come out with None times.
- Build the page from the SAME plan the final render came from, after that render, and spot-check its embedded data (one word time, one layer parameter) against the plan: a page generated from an earlier plan silently ships stale captions, images and parameters, and the reviewer annotates against a piece that no longer exists.
