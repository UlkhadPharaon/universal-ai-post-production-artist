---
name: photo-retouching-and-compositing
description: Polish photos, match composites, and protect face identity.
version: 3.0.0
author: AI Post-Production Lab, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [retouching, compositing, portrait, identity-preservation, color-grading]
    related_skills: [universal-creative-core, photography-and-lighting, digital-art-and-concept-design, graphic-design-and-posters]
---

# Photo Editing, Retouching & Compositing

Execute or critique **portrait retouching, image enhancement, restoration, product cleanup, and realistic compositing** while enforcing **natural skin texture and strict facial identity preservation** (`DISCIPLINES/04-photo-editing-and-digital-retouching.md`, `RESEARCH/photography-and-retouching-research.md`).

## When to Use
- Directing or evaluating portrait retouching, beauty finishing, commercial product cleanup, exposure/color correction, background replacement, or AI-generated/edited portrait audits.
- Identifying why a retouched image or composite looks plastic, uncanny, pasted-in, or exhibits **identity drift**.
- Don't use for: On-set lighting/camera selection (`photography-and-lighting`) or pure poster layout (`graphic-design-and-posters`).

## 1. Portrait Retouching & Identity Preservation Protocol
1. **Color & Exposure First**: Fix white balance casts and recover highlight/shadow roll-off (`Zone II–VIII`) without flattening skin undertones.
2. **Transient Cleanup Only**: Remove active blemishes, dust, wardrobe lint, and flyaway hairs crossing eyes/lips. *Preserve* permanent moles, natural asymmetry, age-appropriate expression lines, and ethnic undertones.
3. **Texture-Safe Tonal Work**:
   - Prefer **Global + Micro-Dodge & Burn** (`1–3%` flow) to blend blotchy shadows and sculpt bone structure *without* blurring pore grain.
   - Use **Frequency Separation** sparingly on the low-frequency tonal layer only—never blur structure or over-stamp texture.
   - Limit sclera/teeth brightening to `10–20%` while keeping subtle upper-eyelid shadow gradient.
4. **AI & Beautification Drift Audit**: Reject any edit showing shifted eye spacing, homogenized nose/jawline geometry, erased laugh lines, vaseline-smooth poreless skin, or grain mismatch between face and clothing (`Sinha et al., 2006`).

## 2. Compositing & Product Finishing Rules
- **6 Physical Matching Laws for Composites**: (1) Horizon & vanishing-point perspective, (2) Matching lens compression, (3) Matching light direction & shadow hardness, (4) Tight ambient-occlusion **contact shadows**, (5) Clean matte edges + environmental color spill/light-wrap, (6) Unified black floor and final organic grain.
- **Commercial Product Cleanup**: Remove dust, scuffs, and rig glare while keeping authentic material textures (brushed metal, leather grain, glass edge refraction) and strict SKU-to-SKU color consistency.

## Pitfalls
- **Plastic Porcelain Skin**: Heavy frequency-separation blur or AI beauty filters erasing human pores.
- **Floating Sticker Composites**: Missing contact shadows or mismatched black levels against distant backgrounds.
- **HDR Halo Glow**: Over-lifted shadows creating muddy outlines around hair and architecture.

## Verification
- Subject's configural facial ratios, distinctive marks, and natural skin pore texture remain 100% recognizable.
- Composites match perspective, key light direction/softness, contact shadow, black floor, and sensor grain.
- Product edits preserve material texture and color accuracy across collections.
