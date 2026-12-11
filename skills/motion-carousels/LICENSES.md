# Third-party components

Bundled:
- Fonts (SIL Open Font License 1.1 unless noted): Anton, Anybody, Fraunces, JetBrains Mono, Archivo, Doto,
  Saira Stencil One, UnifrakturCook; Permanent Marker (Apache License 2.0). From Google Fonts.
- three.js (MIT), esbuild (MIT), playwright-core (Apache-2.0), opentype.js (MIT) — installed by npm for the 3D engine
  (`engines/world3d/kit/package.json`), not shipped in the zip.

Downloaded on first use (not bundled):
- HyperFrames CLI (`npx hyperframes`, see github.com/heygen-com/hyperframes) and GSAP 3 (GSAP standard licence,
  free incl. commercial use) — live engine.
- numpy, opencv-python, Pillow; rembg (MIT) for optional cut-outs; ACE-Step 1.5 (MIT) for optional local music.

Examples: the 3D examples (ENCORE, OFFSHORE, PEARL LAB) use product images made with GPT Image and 3D models made with
Tripo on Higgsfield by the skill's author; the brands are placeholders. Ember & Bun and the live-engine demos are
drawn entirely in code. The skill's own code, examples and the synthesised music are free to use, remix and share.
See each engine's own LICENSES.md for details.
