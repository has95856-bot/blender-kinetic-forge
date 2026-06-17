# Kinetic Forge — Blender Motion Sculpture

A futuristic kinetic 3D sculpture built procedurally in Blender and published as a small GitHub Pages experience.

## What is included

- `create_kinetic_forge.py` — Blender Python scene generator.
- `make_sound.py` — procedural stereo WAV generator.
- `kinetic_forge.blend` — Blender source file.
- `site/kinetic_forge_final.mp4` — final 6-second render with audio.
- `site/kinetic_forge.glb` — exported interactive 3D model.
- `site/poster.png` and `site/contact_sheet.jpg` — preview assets.
- `site/index.html` — GitHub Pages presentation page.

## Build notes

Rendered with Blender 5.0.1 on macOS. Blender 5 exposed image formats for this environment, so the pipeline renders PNG frames and combines them with FFmpeg:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --python create_kinetic_forge.py
python3 make_sound.py
ffmpeg -framerate 24 -i renders/frames/frame_%04d.png -i assets/kinetic_forge_sound.wav \
  -c:v libx264 -pix_fmt yuv420p -crf 20 -c:a aac -b:a 192k -shortest site/kinetic_forge_final.mp4
```

## Verification

- 144 PNG frames rendered.
- MP4 duration: 6.000 seconds.
- Video: H.264, 1280×720, 24 fps.
- Audio: AAC stereo, 48 kHz.
- GLB exported successfully from the Blender scene.
