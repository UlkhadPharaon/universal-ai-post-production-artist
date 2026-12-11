#!/usr/bin/env python3
"""Generate CAPABILITY-INVENTORY.md + capability-inventory.csv from the source
skills tree and the build allowlist. Evidence-based: inclusion decisions are
read from scripts/build_framework.py; everything else is excluded with a reason.
"""
import ast, csv, os, re, json, datetime

SRC = r"C:\Users\ulric\AppData\Local\hermes\profiles\jordan\skills"
DST = r"C:\Users\ulric\universal-ai-post-production-artist"
BUILD = os.path.join(DST, "scripts", "build_framework.py")

# --- extract COPIES allowlist from build_framework.py via AST ---
tree = ast.parse(open(BUILD, encoding="utf-8").read())
copies = []
for node in ast.walk(tree):
    if isinstance(node, ast.Assign):
        for t in node.targets:
            if isinstance(t, ast.Name) and t.id == "COPIES":
                copies = ast.literal_eval(node.value)
included = {src.replace("\\", "/").rstrip("/"): dst for src, dst, _ in copies}
# disciplines folder handled separately
DISC = "creative/creative-intelligence-disciplines"

# --- classify exclusions with reasons (category-level + known-specific) ---
SPECIFIC = {
    "creative/davinci-resolve-mcp": "Desktop NLE automation (Windows). Methodology translated in tool-adapters; code not portable as-is",
    ".archive/davinci-resolve-mcp-automation": "Archived predecessor of the above",
    "creative/resolve-scripted-edit-pipeline": "Resolve-specific pipeline; translated to ffmpeg adapter, not copied",
    "media/voicestudio-tts": "Windows desktop app (VoiceStudio); framework voice route is ElevenLabs",
    "qwen3-tts": "Local GPU TTS (ComfyUI); optional future addition, not default",
    "ace-step": "Local GPU music generation; ACE-Step Cloud route used instead (creative/ace-step-cloud)",
    "creative/ace-music-mcp": "ACE Music MCP (OAuth); add when operator authorizes the service",
    "creative/photocraft": "Windows-only app suite (CLI/MCP), early alpha; PIL/headless-Chrome covers posters",
    "creative/lemo-opuscar-use?": "",
    "film-engine": "No bundled scripts upstream; deterministic-param film pipeline, environment-locked",
    "creative/film-engine": "No bundled scripts upstream; environment-locked",
    "hyperframes-studio": "Human-in-loop studio app, not agent-facing",
    "hyperframes-010-upgrade": "One-shot migration runbook; obsolete post-upgrade",
    "skillspector": "Skill security scanner; ops tooling, not production",
    "agent-stack/bouncer": "Skill-review gate for installs; ops tooling, not production",
    "hyperframes-render-recovery": "Ported with Windows-command caveats (see MANIFEST)",
    "unreal-holographic-material-creation": "Unreal Engine 5 material authoring; no UE5 on target",
    "unreal-mcp": "Unreal Engine 5; no UE5 on target",
    "blender-mcp": "Interactive Blender MCP; headless blender -b covers target use",
    "touchdesigner-mcp": "TouchDesigner; not available on Linux headless target",
    "creative/touchdesigner-mcp": "TouchDesigner; not available on Linux headless target",
    "figma": "Design-file tool; not needed for autonomous production path",
    "creative/figma": "Design-file tool; not needed for autonomous production path",
    "carousel-kit-unused?": "",
}

def reason_for(rel):
    top = rel.split("/")[0]
    for pat, why in SPECIFIC.items():
        if rel == pat or rel.startswith(pat.rstrip("/") + "/"):
            return why
    if rel.startswith(".archive"):
        return "archived/obsolete in source profile"
    if top in ("finance", "blockchain", "smart-home", "gaming", "health", "payments",
               "email", "apple", "security", "mlops", "mlops/inference", "mlops/embeddings"):
        return "out of scope: not post-production"
    if top == "productivity":
        return "out of scope: general productivity, not production"
    if top == "web-development" or top == "web":
        return "out of scope: web delivery tooling, not post-production"
    if top.startswith("github") or top == "software-development":
        return "out of scope: software engineering workflow, not audiovisual production"
    if top == "mlops":
        return "ML ops tooling; only transcription/TTS-relevant routes were ported"
    if top in ("windows-disk-cleanup", "windows-disk-space-audit", "windows-one-click-launchers"):
        return "Windows maintenance tooling; target is Linux"
    if rel in ("creative/hyperframes",):
        return "duplicate of ported hyperframes family"
    if top in ("social-media",) or rel.startswith("social-media/svo-"):
        return "social-platform client ops / SVO-specific brand voice, not production engines"
    if rel.startswith("creative/svo-") or rel.startswith("svo-"):
        return "Studio Voix d'Or client-specific; brand data never ships in the framework"
    if "resolve" in rel.lower() or "davinci" in rel.lower():
        return "desktop NLE path; methodology translated to ffmpeg adapters (tool-adapters/)"
    if "after-effects" in rel.lower() or "premiere" in rel.lower():
        return "desktop NLE/VFX path; methodology translated, code not ported"
    if top in ("humanizer", "creative/humanizer", "creative/unslop", "creative/impeccable",
               "creative/taste-skill", "creative/design-taste-frontend"):
        return "frontend/UI taste tooling; adjacent, not post-production"
    return "not selected after audit (scope, licensing, or redundancy)"

rows = []
for root, dirs, files in os.walk(SRC):
    dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "__pycache__", ".venv", ".venv-win", ".hyperframes")]
    if "SKILL.md" not in files:
        continue
    rel = os.path.relpath(root, SRC).replace(os.sep, "/")
    if rel == ".":
        continue
    sk = os.path.join(root, "SKILL.md")
    txt = open(sk, encoding="utf-8", errors="replace").read()
    m = re.search(r"^description:\s*(.+)$", txt, re.M)
    desc = (m.group(1).strip().strip('"').strip() if m else "")[:160]
    size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(root) for f in fs) // 1024
    if rel == "motion-doctrine":
        status, dest, why = "included", "motion-direction/", "doctrine + seam-gate scripts; included as motion-direction"
    elif rel == DISC or rel.startswith(DISC + "/"):
        status, dest, why = "included", "skills/disciplines/" + rel[len(DISC):].lstrip("/"), "Layer-2 discipline library"
    elif rel in included:
        status, dest, why = "included", included[rel], "allowlisted port (see MANIFEST.md)"
    else:
        status, dest, why = "excluded", "", reason_for(rel)
    rows.append((rel, desc, size, status, dest, why))

rows.sort(key=lambda r: (r[3] != "included", r[0].lower()))
inc = [r for r in rows if r[3] == "included"]
exc = [r for r in rows if r[3] == "excluded"]

mk = []
mk.append("# Capability Inventory — source profile → framework\n")
mk.append(f"Generated {datetime.date.today().isoformat()} from source profile skills tree ({len(rows)} skills with SKILL.md; "
          f"{inc.__len__()} ported / ported-partial, {exc.__len__()} excluded).\n")
mk.append("\n## Summary\n\n")
mk.append(f"- **Included:** {len(inc)} skills/bundles (+22 discipline sub-skills counted individually below)\n")
mk.append(f"- **Excluded:** {len(exc)} — reasoned per row below\n\n")
mk.append("## Included\n\n| Skill (source) | → Destination | KB | Note |\n|---|---|---|---|\n")
for rel, desc, size, _, dest, why in [r for r in inc]:
    mk.append(f"| `{rel}` | `{dest}` | {size} | {why} |\n")
mk.append("\n## Excluded (with reasons)\n\n| Skill | KB | Why |\n|---|---|---|\n")
for rel, desc, size, _, dest, why in exc:
    mk.append(f"| `{rel}` | {size} | {why} |\n")
mk.append("\n## Audit notes (from subagent review)\n\n")
mk.append("""- `creative/creative-intelligence-disciplines` contains **22** sub-disciplines (not 16 as first assumed) — all 22 ported under `skills/disciplines/`.
- `layer3-production-studio` source documents Windows-only ArtCraft suite as execution tools — in the framework, L3 is a thin contract; engines live in `production-engines/` and `tool-adapters/`.
- `hyperframes-render-recovery` carries Windows-specific recovery commands — ported with explicit flag in MANIFEST; operator must adapt paths on Linux.
- `motion-director` is 119 MB (templates/previews) — ported as SKILL.md + scripts only; reference previews NOT shipped.
- `capability-orchestrator` source ships registry-management scripts; framework ships them under `skills/capability-orchestrator/scripts/`, but the framework's own decision loop is documented in `core/capability-orchestrator/SKILL.md` and does not depend on the Python registry.
- `motion-doctrine` ported under `motion-direction/` with its seam-gate scripts; it is doctrine, not a standalone renderer.
- `lightbox` / `papercut` carry one operator's brand defaults — technique portable, palette/font defaults are not; treat as examples, not constraints.
- QC methodology of `creative/delivery-qc` (LUFS gates, true-peak ceiling, black-frame detection) is mirrored in `quality-assurance/QA-DOCTRINE.md`.
- Style-engine reference stack (`reverse-engineer-video-style` + `reverse-any-video` + `style-sampling`) ported nearly intact; it is the most complete portable asset in the profile.
""")
open(os.path.join(DST, "documentation", "CAPABILITY-INVENTORY.md"), "w", encoding="utf-8").write("".join(mk))

with open(os.path.join(DST, "documentation", "capability-inventory.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["skill_source_path", "status", "destination", "size_kb", "description"])
    for rel, desc, size, status, dest, why in rows:
        w.writerow([rel, status, dest or "-", size, desc])
print(f"rows={len(rows)} included={len(inc)} excluded={len(exc)}")
print("wrote documentation/CAPABILITY-INVENTORY.md and capability-inventory.csv")