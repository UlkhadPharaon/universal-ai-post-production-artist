## Description:

Automate Blender headless previews for STL/OBJ/FBX/BIM and multi-part 3D-print models.

This skill is ready for commercial/non-commercial use.

## Publisher:

[lzyling](https://clawhub.ai/user/lzyling)

### License/Terms of Use:

MIT-0

## Use Case:

Developers, designers, and engineers use this skill to generate local headless Blender previews for 3D model review, print handoff, BIM fallback snapshots, and contact sheets without opening the Blender UI.

### Deployment Geography for Use:

Global

## Known Risks and Mitigations:

Risk: The skill writes image outputs to local paths and may overwrite files if the same output path is reused.

Mitigation: Use copies of source assets and choose an explicit preview output directory whose contents can be replaced.

Risk: The contact-sheet workflow depends on Pillow, which may require installing an additional Python package.

Mitigation: Install Pillow only when contact sheets are needed, preferably in a virtual environment with a pinned version.

Risk: Rendered previews can make a model look acceptable without proving printability, watertightness, or physical assembly fit.

Mitigation: Treat previews as visual review artifacts and use dedicated geometry, slicer, or 3MF validation for production handoff.

## Reference(s):

- [ClawHub skill page](https://clawhub.ai/lzyling/skills/blender-render)

## Skill Output:

**Output Type(s):** [guidance, shell commands, code, files]

**Output Format:** [Markdown guidance with inline bash commands and generated PNG render outputs]

**Output Parameters:** [1D]

**Other Properties Related to Output:** [May run local Blender scripts and write preview images or contact sheets to user-selected output paths.]

## Skill Version(s):

1.0.0 (source: server release metadata)

## Ethical Considerations:

Users should evaluate whether this skill is appropriate for their environment, review any generated or modified files before relying on them, and apply their organization's safety, security, and compliance requirements before deployment.
