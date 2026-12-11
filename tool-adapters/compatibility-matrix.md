# Tool Adapters — Compatibility Matrix & Desktop-NLE Translations

The orchestrator consults this matrix at decision-loop step 6 (resolve dependencies).
Classes: **1 direct** · **2 config needed** · **3 alternative needed** ·
**4 remote service** · **5 unsupported**.

## Compatibility matrix (Linux headless, CPU-first)

| Capability | HyperFrames | ffmpeg | Blender -b | faster-whisper | Chrome headless | Remote API | Windows desktop apps |
|---|---|---|---|---|---|---|---|
| Kinetic type / motion graphics | **1** | 3 (drawtext, limited) | 3 | — | (via HF) | — | AE: 5 |
| Video assembly / cuts / concat | 3 (via HF segments) | **1** | — | — | — | — | Resolve/Premiere: 5 |
| Transcode / finishing / QC | — | **1** | — | — | — | — | 5 |
| 3D scenes / data-viz 3D | 3 (Three.js in HF) | — | **1** | — | 3 | — | UE: 5 |
| Voiceover | — | 3 (normalize only) | — | — | — | **1** (ElevenLabs) | local TTS: 5 |
| Music generation | — | — | — | — | — | **1** (ACE-Step cloud) | local ACE-Step: 5 on CPU VPS |
| Image generation | — | — | — | — | — | **1** (FAL/CF/Replicate) | ComfyUI local: 5 w/o GPU |
| Transcription / subtitles | — | — | — | **1** | — | 3 (API whisper) | Subtitle Edit: 5 |
| Background removal | — | 3 | — | — | — | **1** (or rembg via pip: 2) | 5 |
| Poster / thumbnail | **1** (HTML→screenshot) | 3 | — | — | **1** | 3 | PhotoCraft: 5 |
| Captions / word-locked motion | **1** | 3 (subtitles filter, static) | — | **1** (timestamps) | — | — | 5 |
| Audio mix / ducking / SFX | 3 (HF audio timeline) | **1** (amerge, sidechaincompress, loudnorm) | — | — | — | 3 | Fairlight/Audition: 5 |
| Color grading | 3 (CSS filters in HF) | **1** (eq/colorbalance/lut 3D) | — | — | — | — | Resolve: 5 |

## Desktop-NLE methodology translations

The frameworks' desktop skills carry valuable METHODOLOGY that must survive even where
the software cannot. Translations:

| Desktop methodology | Source | Headless translation |
|---|---|---|
| Resolve timeline edit / markers / inserts | davinci-resolve-mcp, resolve-scripted-edit-pipeline | ffmpeg concat + segment extraction driven by an edit-decision-list JSON; markers → cut list with timecodes |
| Resolve ReplaceClip safety (identify by timeline usage, never by frame count) | project lesson | same rule in EDL tooling: resolve clip identity by its position in the cut list, verify by re-reading the timeline |
| Premiere multicam / rough-cut rhythm | editorial methodology | rough-cut = assembly by timecode table; rhythm review via contact sheets + scene-change detection |
| After Effects motion presets / expression-driven motion | AE automation | GSAP timelines in HyperFrames; expression logic → easing functions per motion doctrine |
| Fairlight mixing / ducking | audio methodology | ffmpeg sidechaincompress + loudnorm two-pass; ducking curves scripted per VO segment |
| Resolve color management (Rec.709 etc.) | grading methodology | ffmpeg color space flags + optional 3D LUT; verify tags after encode (never re-tag without conversion) |
| loudness delivery standards (-14 LUFS etc.) | delivery QC | `loudnorm=I=-14:TP=-1.0:LRA=11` measured with print_format=json, applied two-pass |

## Adapter interface (how engines are called)

Every engine adapter exposes the same minimal CLI contract so the orchestrator can
swap engines without changing workflow logic:

```
render   --composition <dir> --out <file> [--fps N] [--w N --h N] [--concurrency N]
assemble --edl <json> --inputs <dir> --out <file>
measure  --file <file>            # specs+audio JSON (ffprobe/loudnorm/astats)
frames   --file <file> --times <list|fps> --out <dir>   # QC frame extraction
```

Adapters live in `tool-adapters/adapters/` (one script per engine). The default
adapter set: `hyperframes`, `ffmpeg`, `blender`, `whisper`, `chrome-screenshot`.