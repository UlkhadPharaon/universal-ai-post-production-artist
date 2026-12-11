---
name: spot-revision-pipeline
description: Re-render and re-deliver an approved spot after a small fix.
version: 1.1.0
author: Jordan
license: MIT
category: creative
tags: [spot, revision, hyperframes, davinci-resolve, delivery]
metadata:
  hermes:
    tags: [spot, revision, hyperframes, davinci-resolve, delivery]
    related_skills: [davinci-resolve-mcp, background-removal, hyperframes-render-recovery]
---

## When to Use

An approved/delivered spot gets a small change (text, portrait, card, audio bed) and both
language masters must be re-exported. NOT for new productions from a brief — that is a
production job, not a revision.

# Approved-spot revisions — fix, re-render, re-deliver

Class of task: a delivered, client-approved spot needs one small change (a word, a
portrait, a card) and **both language masters** must be re-exported. Never rebuild the
film — carry the fix through the existing chain with the fewest new artifacts.

## The chain (in this order)

1. **Fix at the source, never in Resolve.** Titles, cards and graphics live in the
   HyperFrames composition (`_work/<project>/index.html` + `assets/`); the Resolve
   timelines only carry the client's audio cuts and time-remapping. Editing a Resolve
   title means maintaining two designs forever.
2. **Re-render the whole composition** (`hyperframes render -o renders/<NAME>_vN.mp4`).
   The render is deterministic, so the only pixels that change are the fix. Keep the
   version counter rising (v15 → v16 → …) so the pool item name stays unique.
3. **Conform by `ReplaceClip`, not by rebuilding timelines** — the client's audio cuts,
   trims and retimes live in those timelines. Same frame rate, resolution and **frame
   count** as the outgoing render (ffprobe both first) or the retimes break. Full
   procedure + pitfalls: skill `davinci-resolve-mcp`.
4. **Re-export both masters** from the render queue with the delivered settings
   (MP4 / H.264, AAC 48 kHz, mark in/out). A queued job whose status reads `Complete`
   does **not** re-run — add a fresh job per master.
5. **Verify the delivered files, not the intermediate**: ffprobe both, and one still per
   changed card **per language**, sampled at each timeline's own timecode — a retimed
   language master shifts every card by the stretch factor.

## Backups before overwriting a delivered master

Copy the current `_livraison/*.mp4` into `_livraison/BACKUP_<what-changed>/` before the
first render writes over them, and record the revision in the delivery notes
(`LISEZ-MOI.md`): what changed, the chain used, where the backups are. The client
frequently asks to flip a decision afterwards; a named backup folder makes the flip a
re-render, not a reconstruction.

## Picture-locked sound revisions

When the change is **sound only** (new score, new ambience, new Foley) and the picture is approved, do not re-render the image. Decode the official source score to PCM, fit the real source interval to the locked edit without stretching the narration, apply voice-triggered ducking and named gain automation, mix from the preserved stems, then remux the unchanged video and subtitle streams. Compare payload hashes and packet timing for video and subtitles, verify zero AAC sync lag against the PCM mix in several windows, measure the score under the first line and in the closing pause, and deliver the revision as a new file with the previous master preserved. Procedure: in skill `svo-documentary-collage`, reference `references/picture-locked-music-revision.md`.

## Gates (never skip)

- **Stills before declaring done** — one frame per changed card per language, actually
  looked at. "Rendered without error" is not evidence the text or the face is right.
- **Diff against the previous render's stills, not against memory.** One changed card
  does not license touching its neighbours.

## Portrait swaps in medallion cards

- Cut the new photo first (skill `background-removal`), then recompute the card's `<img>`
  style so the head lands on **the same anchor every other card uses**: measure head
  centre and height from the alpha profile, scale to the hole's contract, and check the
  composite numerically before committing to a full render.
- **Keep both variants one swap apart**: the cutout PNG *and* a byte-copy of the flat
  photo, with the previous cutout archived. Clients flip between « détouré » and
  « tel quel » on the same photo; leaving both behind makes the flip a `src` change plus
  one 5-minute render.

## When the user pushes for speed

Start the long pole immediately (the render), run verification while it runs, and report
**Done / Evidence / Next** in a few lines. Impatience is a signal to reorder the work,
not to skip the gates — the stills gate stays, the prose goes.

## Pitfalls

- **Do not hard-delete a source file on a bare "delete" instruction.** Archive
  irreplaceable variants (a native-language composition) and flag it — recovery beats
  obedience when no backup exists. The delivered chain usually does not reference them.
- A retimed language timeline maps source→master time by the stretch factor; sampling a
  card at its source timecode in the master QC's the wrong card.
- Check free RAM before a full re-render: this host has ~15 GB shared RAM and zombie
  capture processes from earlier attempts eat most of it (skill
  `hyperframes-render-recovery`).
- A tool timeout leaves orphan processes holding GB — sweep them before the next render.
