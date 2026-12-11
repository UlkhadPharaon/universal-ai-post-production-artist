# Skylight on Windows under Hermes

- **Never claim a render is done without probing it** (`ffprobe` duration, streams, loudness) and eyeballing at least one frame per scene.
- `pc render` outlives the 300 s foreground tool cap and can't be killed cleanly — run it as a background job with completion notification, never with a 300 s foreground timeout (orphaned `.scenes.hf-transaction-*` dirs in `work/` are the scar; delete them). `pc cut` lingers after printing but writes outputs first — presence of `words.json` = success.
- Hermes `.env` sets `PYTHONPATH` to a cp314 site-packages that shadows the venv — `pc.mjs` strips it for its Python calls; keep that line when editing the skill.
- `pc.mjs` resolves npx with `shell:true` on Windows: arguments with spaces MUST be quoted or they split (fixed in `run()`).
- faster-whisper + PyAV (`av` 19) is broken (`av.open(metadata_errors=...)` TypeError) — the skill's `transcribe()` decodes via ffmpeg to a numpy float32 array instead, defaults to `large-v3-turbo` with language auto-detect (set `PC_WHISPER` / `PC_WHISPER_LANG` to override).
- Speaker identity cannot be inferred from position alone: check a mouth-movement frame before placing name cards on a speaker — both speakers may open scenes.
