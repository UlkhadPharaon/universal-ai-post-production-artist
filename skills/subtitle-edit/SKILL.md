---
name: subtitle-edit
description: Use when transcribing, captioning or converting subtitles.
version: 2.0.0
author: Jordan
license: MIT
metadata:
  hermes:
    tags: [subtitles, transcription, whisper, tts, seconv, ffmpeg, ocr]
    related_skills: [embedded-captions, media-use, captions-overlay]
---

# Subtitle Edit 5 + seconv

Local, offline subtitle suite. Two surfaces: the **GUI** (interactive review, waveform sync, QC) and **`seconv`** (headless CLI — the automation surface). For any scripted/batch work use `seconv`; the GUI's own command line is dead in v5.

## When to Use

- Transcribe audio/video to subtitles locally (whisper.cpp, no cloud, no VRAM cost).
- Convert between subtitle formats (380+ formats) in bulk or in CI.
- Extract or OCR hardcoded subtitles from MKV/MP4/Blu-ray `.sup`.
- QC a subtitle file (overlaps, line length, gaps) before delivery.
- Burn subtitles into a video with styling + effects.
- Generate a TTS voiceover from a script (Piper).
- Not for: waveform-level audio editing or NLE work — use Resolve/Premiere.

## Install map (this machine, verified 2026-11-27)

| What | Path |
|---|---|
| GUI | `C:\Program Files\Subtitle Edit\SubtitleEdit.exe` (5.5.0-beta15) |
| **seconv** | `C:\Users\ulric\AppData\Local\Tools\seconv\seconv.exe` (5.4.0, on User PATH) |
| Settings | `%APPDATA%\Subtitle Edit\Settings.json` |
| whisper.cpp engine | `%APPDATA%\Subtitle Edit\SpeechToText\CppVulkan\` |
| STT models | `%APPDATA%\Subtitle Edit\SpeechToText\Cpp\Models\` |
| TTS | `%APPDATA%\Subtitle Edit\TextToSpeech\Piper\` |
| OCR DBs | `%APPDATA%\Subtitle Edit\OCR\` (`Latin.nocr`, `Latin.db`, `Cyrillic.nocr`) |

Kept models (deliberate): `small.bin` (466 MB, fast) + `large-v3-turbo.bin` (1.6 GB, pro). TTS voice: `en_US-ryan-high.onnx`.

## Pitfalls (each cost real time — read before acting)

1. **`SubtitleEdit.exe /convert` hangs in v5** (spawns GUI, waits, `rc=124` at 420 s). v5 moved the CLI to `seconv`. Never retry `/convert`.
2. **`seconv` is not bundled in every build** — the beta shipped without it. Get `SeConv-Windows-x64.zip` from the GitHub release; keep `seconv.exe` + `libse.xml` + `libHarfBuzzSharp.dll` + `libSkiaSharp.dll` together.
3. **`C:\Program Files` needs elevation** — install seconv to `%LOCALAPPDATA%\Tools\seconv`, add to User PATH.
4. **`FfmpegPath` must be the real exe.** The WinGet shim `%LOCALAPPDATA%\Microsoft\WinGet\Links\ffmpeg.exe` is a symlink SE can't launch (`untrusted mount point`). Fix `Settings.json` → `General.FfmpegPath` (NOT top level, NOT `Options`) → the resolved `...\Packages\Gyan.FFmpeg_...\bin\ffmpeg.exe`. Back up + validate JSON.
5. **MSYS `$TMPDIR` is invisible to native exes.** Pass `C:/Users/...` forward-slash native paths. A bare `/tmp/...` silently produces nothing.
6. **`--output-filename` without `--output-folder` writes to the process CWD** (e.g. `C:\Users\ulric\`), NOT the input dir. Always pass both.
7. **Format IDs come from the catalog, not guesswork.** `ttml`, `scc`, `pjs`, `vplayer`, `rt`, `dfxp` are invalid tokens → `Unknown subtitle format`. Real IDs: `DFXPBasic`, `SubViewer2.0`, `MPlayer2`, `EBUSTL`, `AdvancedSubStationAlpha`, `WebVTT`, `SAMI`, `SubRip`. Run `seconv formats --json`.
8. **`--track-number` is the absolute 1-based stream index** (video=1, audio=2, first sub=3), NOT the subtitle ordinal. `--track-number:1` on a 1-sub MKV fails; `3` works. Omit it to extract all sub tracks.
9. **`--multiple-replace` is a silent no-op in 5.4.0** — tried plain CSV, header CSV, SE5 `.template` JSON, and legacy XML; none applied (rc=0, text unchanged). Don't rely on it; use a post-pass.
10. **`--profile` requires `--settings:<path.json>`** — alone it errors `--profile requires --settings`.
11. **`dump-settings` is JSON but has a BOM** — parse with `utf-8-sig`, not plain `utf-8`.
12. **`lint` uses a different JSON envelope** than conversions: `{totalFiles, cleanFiles, totalIssues, files:[{path, issueCount, issues:[{type,paragraphNumber,message}]}]}` — no `success` field. Conversions use `{success, totalFiles, successfulFiles, failedFiles, files:[{input,output,success,error,warnings}], errors, warnings}`.
13. **Recursive size scans on model trees time out** (AV on multi-GB blobs). Use PowerShell `Get-ChildItem -Recurse -File | Measure-Object -Sum Length`.
14. **SE recreates empty engine folders on launch** (`KokoroTtsCpp`, `OmniVoice`, …). 0 bytes — ignore.
15. **Launching the GUI from a tool call blocks** — `SubtitleEdit.exe --help` opens a window. Kill stray `SubtitleEdit` processes after.
16. **Unknown option = exit 1 + suggestion**, never a silent no-op. Only exit codes are 0 and 1.
17. **`-owts` writes an empty `.wts` on Windows** — it asks for a macOS Courier font (`font not found ... please specify a monospace font with -fp`) and saves 0 bytes while `-osrt` succeeds. Do not read the 0-byte file as a decode failure; parse the word spans from the SRT.

## Speech to text (whisper.cpp, Vulkan)

Engine: `SpeechToText/CppVulkan/whisper-cli.exe`. Settings: `WhisperChoice: "CPP Vulkan"`, `WhisperModel: large-v3-turbo`. Uses the **RTX 3050 via Vulkan** (small = 487 MB on GPU).

```bash
CLI="$APPDATA/Subtitle Edit/SpeechToText/CppVulkan/whisper-cli.exe"
MODELS="$APPDATA/Subtitle Edit/SpeechToText/Cpp/Models"
VAD="$APPDATA/Subtitle Edit/SpeechToText/CppVulkan/ggml-silero-v6.2.0.bin"
# fast draft, auto language, no timestamps
"$CLI" -m "$MODELS/small.bin" -l auto -t 4 -nt -f in.wav
# pro master, French, with VAD + segment timestamps
"$CLI" -m "$MODELS/large-v3-turbo.bin" -l fr --vad -vm "$VAD" -t 4 -f in.wav
```

- `-l auto` detects; `-l fr`/`-l en` is faster and more stable when known.
- `-nt` = no timestamps (plain text). Drop for `.srt`-style output.
- `--vad -vm <silero.bin>` = voice activity detection; skips silence, auto-splits segments. **VAD finds 0 segments on non-speech (sine tones) — expected.**
- `-sow` = split on word; `-ml N` = max segment chars; `-bo N` = best-of. **`-ml 1 -osrt` is the local word-level alignment path** (one word per cue with tight spans) when `faster-whisper` is unavailable. Group cues into phrases by ~0.55 s gaps plus sentence-ending punctuation, then correct spelling against the approved script without moving the timings.
- Load dominates: small ~5 s, large-v3-turbo ~14–19 s. Batch many files per process.
- Output goes to **stdout**; use `-of <prefix>` to write files, or redirect.
- Verified: TTS→WAV→both models; French speech transcribed with correct accents and segment times.

## Text to speech (Piper)

Voice `en_US-ryan-high` (22.05 kHz mono, RTF ≈ 0.47).

```bash
P="$APPDATA/Subtitle Edit/TextToSpeech/Piper"
echo "text" | "$P/piper.exe" -m "$P/en_US-ryan-high.onnx" -f out.wav
```

## seconv — the automation surface

```bash
S="C:/Users/ulric/AppData/Local/Tools/seconv/seconv.exe"
"$S" in.srt ass --overwrite                          # convert (135 ms)
"$S" movie.mkv subrip --track-number:3 --overwrite    # extract absolute stream 3
"$S" subs.sup subrip --ocr-engine:nocr --ocr-db:Latin.nocr
"$S" info movie.srt --json                            # format/duration/language
"$S" lint *.srt --json                                # exit 1 on issues (CI)
"$S" formats --json                                   # 406 formats (360 writable)
"$S" --help-json                                      # 111 options, 28 operations
"$S" list-ocr-engines / list-fce-rules / list-encodings --json
"$S" dump-settings                                    # libse defaults (BOM)
```

- Syntax: `seconv <input> <format> [--option:value]`. `--opt:v`, `--opt=v`, `--opt v` all work. Legacy SE4 `/param:value` auto-translated.
- **`--json` on every subcommand**; stdout is always a single JSON doc (success or failure).
- **406 formats** (360 writable, 46 input-only). Common writable IDs: `SubRip`, `AdvancedSubStationAlpha`, `WebVTT`, `SAMI`, `DFXPBasic`, `EBUSTL`, `SubViewer2.0`, `MPlayer2`.
- **28 operations**: `--fix-common-errors`, `--split-long-lines`, `--remove-text-for-hi`, `--offset:`, `--renumber:`, `--fps:`/`--target-fps:`, `--change-speed:`, `--merge-continuation-lines`, `--balance-lines`, `--beautify-time-codes`, `--redo-casing`, `--remove-formatting`, `--fix-rtl-via-unicode-chars`, `--apply-duration-limits`, `--bridge-gaps:`, `--delete-first:`/`--delete-last:`, etc.
- **`--fix-common-errors-rules:`** takes comma-separated FCE IDs (41 rules) or `all,-RuleId`. `FixCommonOcrErrors` repairs OCR confusions (`HeIIo`→`Hello`, `LlNE`→`LINE`, `FlXED`→`FIXED`).
- **`--settings:<json>`** overrides libse defaults (e.g. `subtitleLineMaximumLength`, `minimumMillisecondsBetweenLines`). `--profile` needs it.
- **`--assa-style-file:`** applies a `[V4+ Styles]` block. **`--burn-in-video:`** burns with ffmpeg (needs ffmpeg on PATH); output `<stem>_burn-in.mp4`; **`--burn-in-effects:fade,font-kerning`** adds motion.

### OCR (image-based subs)

```bash
# SRT -> Blu-ray sup (image)
"$S" clean.srt bluraysup --resolution:1920x1080 --overwrite
# sup -> SRT via built-in nOCR
"$S" rt.sup subrip --ocr-engine:nocr --ocr-db:"$APPDATA/Subtitle Edit/OCR/Latin.nocr" --overwrite
# repair OCR confusions
"$S" ocr.srt subrip --fix-common-errors --fix-common-errors-rules:FixCommonOcrErrors --overwrite
```

- Engines: `tesseract` (needs binary on PATH — not installed here), `nocr` + `binaryocr` (built-in, need `--ocr-db`), `ollama`/`llamacpp` (HTTP), `paddle`, `applevision` (macOS).
- Round-trip verified: SRT→sup→SRT in 377 ms; classic confusions repaired by `FixCommonOcrErrors`.

### Translate

Engines: `llamacpp`, `ollama`, `lmstudio`, `openai-compatible`, `libretranslate`, `nllb-serve`, `nllb-api`, `deepl`. Needs a running backend; `llamacpp` auto-starts `llama-server` if installed. The local FreeLLMAPI gateway (port 31415) serves an HTML SPA on `/models`, not a raw API — `openai-compatible` translate could not be validated against it.

## Batch transcription script

`scripts/whisper-batch.sh` — folder → SRT, both models, VAD, lint gate. **Verified end-to-end** (3 files → 6 SRTs, exit 0).

```bash
bash scripts/whisper-batch.sh <input_dir> [out_dir] [small|turbo|both] [lang]
# e.g.
bash scripts/whisper-batch.sh ./rus ./srt both fr
```

- Recurses; accepts `.wav/.mp3/.m4a/.aac/.flac/.mp4/.mkv/.webm/.mov`.
- Per file: `ffmpeg` → 16 kHz mono WAV → `whisper-cli -osrt` → `seconv --fix-common-errors --split-long-lines` → `lint`.
- Output: `<stem>_small.srt` / `<stem>_turbo.srt` (or `<stem>.srt` in single-model mode).
- Exit 0 only if every file produced a lint-clean SRT; `warn` = lint issues, `!` = failure.
- Override tool paths via `SECONV=` / `FFMPEG=` env vars.

### whisper-cli flags that cost time to discover

- **`-osrt` writes real SRT.** `-otxt` writes plain text that `seconv` **cannot** parse (`Unable to determine subtitle format`). Use `-osrt`.
- **`-of` takes a BARE stem** — it appends `.srt`/`.txt` itself. Passing `out.txt` yields `out.txt.txt`.
- **Every path arg must be a Windows path** (`cygpath -w`). The native exe cannot read MSYS `/c/...` paths — `-m`, `-vm`, `-of`, `-f` all silently fail otherwise.
- **`-otxt`/`-osrt` are required**; `-of` alone writes nothing.
- `%APPDATA%` is Windows-form; convert with `cygpath -u` before building paths, and engines live under `%APPDATA%\Subtitle Edit` (not `%APPDATA%` directly).

## Standard pipeline

1. `ffmpeg` → 16 kHz mono WAV.
2. `whisper-cli` small (draft) or large-v3-turbo (master), `--vad` for silence, `-l fr/en` when known.
3. `seconv` to delivery format + `--fix-common-errors` (+ `FixCommonOcrErrors` after OCR).
4. `seconv lint --json` as QC gate.
5. Optional `--burn-in-video:` for hard-subtitled master.

## QC gate

Never report done without: `seconv lint` clean (or issues explained), `ffprobe` on any burned video, and a read of the output file's head.

**Phrase timings are not a deliverable caption file.** `seconv lint` rejects lines over 43 chars, gaps under 24 ms and cues over 8 s. Reflow phrase text into ≤42-char lines, scale each line’s span inside its phrase, and end every cue except the last at least ~0.03 s before the next start. Expect a zero-issue lint before delivery.
