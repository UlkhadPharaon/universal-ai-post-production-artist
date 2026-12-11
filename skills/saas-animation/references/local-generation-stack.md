# Local generation stack (this machine)

How to run and drive ComfyUI locally for stills, music and voice, with the recipes that were verified to work here.

## Standing rules

- **Verify presence before promising an asset.** `comfy env` for the workspace and server state, `curl
  http://127.0.0.1:8188/system_stats` for a live server, `curl /object_info/UNETLoader` for what is actually
  loadable, `ls custom_nodes` for installed nodes, and `ls` the model folder. Report honestly what is missing and hand
  over install commands — never assume a pipeline is usable because it was mentioned.
- **Kill jobs you started, then write.** On a stop request: `POST /interrupt`, then `POST /queue` with
  `{"clear": true}`. An interrupted job leaves nothing half-written; do not restart it to "finish".
- **Cold start is minutes, not seconds, on 4 GB VRAM.** Models larger than VRAM stream in, so the first image of a
  session can take 3+ minutes. The model stays warm afterwards — batch every seed of a prompt in one session and
  never re-queue the same prompt just because the first run was slow.
- **Never embed multi-line Python with quotes inside a tool_call argument** — the transport's JSON parser fails on
  nested quotes and backslashes. Write the script to disk and reference it by path.

## Launch

```
comfy launch --background -- --port 8188
```

ComfyUI Desktop install lives under `.../Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI`; shared models are at
`.../ComfyUI-Shared/models` and reach the server through that install's `extra_model_paths.yaml`. Health:
`curl -s http://127.0.0.1:8188/system_stats`.

## Stills — Moss image

API graph, built by hand (UI workflows that use a subgraph — a UUID node type — are not executable as saved):

| node | values that work here |
|---|---|
| `UNETLoader` | `moss_image_sft_int8_convrot.safetensors`, weight_dtype `default` |
| `CLIPLoader` | `qwen3.5_9b_w4a8_gptq.safetensors`, type `moss_image` |
| `VAELoader` | `flux2-vae_small.safetensors` |
| `CLIPTextEncode` (pos/neg) | prompt / empty string |
| `EmptyFlux2LatentImage` | 1344x768 (16:9), batch 1 |
| `KSampler` | `er_sde`, steps 25, cfg 2.5, euler/simple, denoise 1 |
| `VAEDecode` + `SaveImage` | — |

Runner pattern: submit to `/prompt` with a `client_id`, poll `/history/<id>` until the entry appears, then download
`/view?filename=...&subfolder=...&type=output`. Confirm enum names through `/object_info` first — exact strings matter.

**Prompt rules.** Describe a photograph, not a concept: lens, film stock, direction of light, palette, depth of
field. One light source. Always end with `no text, no logos` — generated text is illegible anyway and every label is
placed in the edit. Generate 2–3 seeds per prompt and pick by looking, not by the prompt's promise.

## Music — ACE-Step 1.5

Local split graph (ComfyUI template "ACE Step 1.5", no custom nodes):

```
UNETLoader(acestep_v1.5_turbo) -> ModelSamplingAuraFlow(shift=3)
DualCLIPLoader(qwen_0.6b_ace15, qwen_1.7b_ace15, type=ace) -> TextEncodeAceStepAudio1.5(caption, lyrics, seed)
VAELoader(ace_1.5_vae) -> EmptyAceStep1.5LatentAudio(seconds=duration)
KSampler: 8 steps, cfg 1.0, euler/simple  (negative = ConditioningZeroOut)
VAEDecodeAudio -> SaveAudio
```

- On <=6 GB VRAM the LM planner is absent: **the caption is the whole brief**, and CFG 1 makes the negative inert —
  state `fully instrumental, no vocals, no choir, no lyrics` positively in the caption, never in the negative.
- Use the lyrics field as a section map: `[Intro - instruments, 0:00-0:04]`, `[instrumental]`, `[Build …]`,
  `[Act …]`, `[Outro …]`, proportional to the target duration.
- Cloud (API key already configured) runs the XL 4B planner, ~9 s for a 30 s track, zero local VRAM and far better
  structure — default for a deliverable; local only when a reproducible seed matters.
- 30 s tracks often end abruptly: re-seed, or render a separate outro and cross-fade. Name files with the seed.

## Voice — Qwen3-TTS

- **One WAV per shot**, named after its beat (`vo_05_action.wav`). Per-line files mean a re-time of one shot never
  re-records the read.
- Settings that read well: `language` matching the VO, `speed` 0.95, `emotion` `calm` (neutral on number lines),
  speaker chosen by trial from 0–5.
- End every line with a full stop followed by a space — without it the model clips the tail and you get artifacts.
- On 4 GB VRAM only the 0.6B CustomVoice FP16 weights fit; a 4-bit GGUF talker is the fallback. Node install:
  `custom_nodes/ComfyUI-Qwen-TTS` from flybirdxx plus its `requirements.txt`. Verify the node and model exist before
  scheduling VO work; if absent, deliver the script and the install commands and say the local read is not possible
  yet.

## Mix chain

VO to -12 LUFS (TP -1), music to -22…-26 LUFS (lower when the voice carries the ad), duck the music -6 dB under the
VO (attack ~120 ms, release ~500 ms), sum to -14 LUFS integrated with TP -1.5, then mux
`ffmpeg -i ad.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest`.
Verify with `ffmpeg -i mix.wav -af loudnorm=print_format=summary -f null -`.
