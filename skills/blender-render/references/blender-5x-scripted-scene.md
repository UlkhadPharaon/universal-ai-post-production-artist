# Blender 5.x — scripted scene renders (motion, VFX, product visuals)

Skeleton for a headless scripted scene: build in `bpy`, render a PNG sequence, encode
once with ffmpeg. Verified on Blender 5.2.0 LTS + Eevee.

## Host driver (run outside Blender)

```python
# Resolve the interpreter from the venv you created — never inherit a launcher shim,
# and always pass the script path explicitly.
py = ROOT / ".venv" / "Scripts" / "python.exe"
subprocess.run([BLENDER, "-b", "--factory-startup", "--python", str(script), "--",
                f"width={w}", f"height={h}", f"fps={fps}", f"seconds={sec}",
                f"out={outp}", f"seqdir={seqdir}"], timeout=900)

# then, only if frames exist
subprocess.run(["ffmpeg", "-y", "-framerate", str(fps), "-start_number", "1",
                "-i", str(seqdir / "f_%04d.png"),
                "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(outp)])
```

- `seqdir` must exist before render: `os.makedirs(seqdir, exist_ok=True)` inside the script.
- `ok = frames_exist and mux.returncode == 0` — a render that wrote zero frames is a
  FAIL even though Blender exited 0.
- Render smoke-test the driver with a 2 s / 1280x720 piece first; Eevee is fast.

## Scene script (inside Blender)

```python
import bpy, math, os
def _keypoints(obj):
    try:
        action = obj.animation_data.action
        slot = action.slots[0]                       # 5.x: actions own slots
        for layer in action.layers:                  # 5.x: no action.fcurves
            for strip in layer.strips:
                for fc in strip.channelbag(slot).fcurves:
                    yield from fc.keyframe_points
    except Exception:
        return

sc = bpy.context.scene
sc.render.resolution_x = W
sc.render.resolution_y = H
sc.render.fps = FPS
sc.frame_start = 1
sc.frame_end = int(FPS * SEC)
sc.render.engine = 'BLENDER_EEVEE'                  # NOT BLENDER_EEVEE_NEXT
sc.render.image_settings.file_format = 'PNG'        # no movie writer in 5.x
sc.render.image_settings.color_mode = 'RGB'
sc.render.filepath = os.path.join(seqdir, "f_")   # zero-padded, start_number=1
```

### Depth stack (BG / MG / FG)

A single floating subject reads as a flat cutout. Build three layers so the frame
has parallax: a backdrop plane, the subject at mid-ground, and a near element that
crosses in front of it — occlusion is the depth cue, not blur.

### Material: shaded form + rim emission

```python
mat = bpy.data.materials.new("Subject"); mat.use_nodes = True
nt = mat.node_tree; nodes = nt.nodes; nodes.clear()
mix  = nodes.new("ShaderNodeMixShader")
emit = nodes.new("ShaderNodeEmission"); emit.inputs[0].default_value = (r, g, b, 1); emit.inputs[1].default_value = 3.0
bsdf = nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Base Color"].default_value = (r, g, b, 1)
bsdf.inputs["Roughness"].default_value = 0.30; bsdf.inputs["Metallic"].default_value = 0.45
lw   = nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.55
out  = nodes.new("ShaderNodeOutputMaterial")
nt.links.new(emit.outputs[0], mix.inputs[0])
nt.links.new(bsdf.outputs[0], mix.inputs[1])
nt.links.new(lw.outputs[1],   mix.inputs[2])       # blend emission at the rim
nt.links.new(mix.outputs[0],  out.inputs[0])
```

### Compositor group (5.x form)

```python
cg = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
sc.compositing_node_group = cg
iface = cg.interface
iface.new_socket("Render Image", in_out="INPUT",  socket_type="NodeSocketColor")
iface.new_socket("Final Image",  in_out="OUTPUT", socket_type="NodeSocketColor")
cn = cg.nodes
rl = cn.new("CompositorNodeRLayers")     # MANDATORY — without it the group renders black
gi = cn.new("NodeGroupInput"); go = cn.new("NodeGroupOutput")
gl = cn.new("CompositorNodeGlare")
gl.inputs["Type"].default_value      = 'Fog Glow'   # UI label, not FOG_GLOW
gl.inputs["Quality"].default_value   = 'High'
gl.inputs["Threshold"].default_value = 0.35
gl.inputs["Strength"].default_value  = 0.70
gm = cn.new("ShaderNodeMix"); gm.data_type = 'RGBA'; gm.blend_type = 'ADD'

def _sock(pool, name, bl):                 # dup sockets per data type
    return [s for s in pool if s.name == name and s.bl_idname == bl and s.enabled][0]
A = _sock(gm.inputs,  "A",      "NodeSocketColor")
B = _sock(gm.inputs,  "B",      "NodeSocketColor")
R = _sock(gm.outputs, "Result", "NodeSocketColor")

cg.links.new(rl.outputs["Image"], gl.inputs["Image"])
cg.links.new(rl.outputs["Image"], A)          # original render
cg.links.new(gl.outputs["Glare"], B)          # bloom
cg.links.new(R, go.inputs["Final Image"])     # links live on the GROUP
```

### Camera and keys

- Slow cubic move: smoothstep `e = t*t*(3 - 2*t)`, then `kp.interpolation = 'BEZIER'`
  via `_keypoints(obj)`. Keep the angular rate low — fast linear sweeps read as cheap.
- `cam_d.sensor_width` + `lens=16` gives the ultra-wide establishing framing.
- Verify the subject is in frame at rest before animating; a too-close subject
  crops the frame and no amount of grading recovers it.

## QC before believing the render

```python
from PIL import Image; import statistics
im = Image.open(frame).convert("L")
px = list(im.get_flattened_data()) if hasattr(im, "get_flattened_data") else list(im.getdata())
mean, mx = statistics.mean(px), max(px)
print(f"mean={mean:.1f} max={mx} nonzero={sum(1 for p in px if p > 0)}/{len(px)}")
```

- `mean == 0 and max == 0` = structurally black (compositor wiring / lights / camera),
  not an artistic choice. Debug the scene, do not raise light energy.
- `mean > 40` with a visible subject = usable exposure.
- Always run `ffprobe` on the muxed output for duration / fps / resolution, and
  read a mid-sequence frame with a vision check for composition, glow and occlusion.
