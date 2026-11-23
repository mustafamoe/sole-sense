# Device assembly guide

Builds the complete SoleSense: the handle with its electronics and built-in head plug, the slim pressure head, the vibration head, fitting a head with a push and a 35° twist, and the first power-up. It follows the [build guide](../../hardware/docs/BUILD_GUIDE.md).

- [1080p narrated video](../../output/video/SoleSense_Assembly_Guide.mp4) with [English captions](../../output/video/SoleSense_Assembly_Guide.srt) and a [timed transcript](TRANSCRIPT.md)
- [Printable guide, 27 pages](../../output/pdf/SoleSense_Assembly_Guide.pdf): one step per page, then the joint, plug and springs up close, ports and sensor gap, wiring, a pre-power checklist and calibration notes

The video has 22 chapter markers, 24 fps assembly motion, synthetic English narration and selectable captions. There is no music. Illustrations import the actual assembly meshes. Exploded offsets show order only; screws, inserts and wires are simplified, and most views leave wires out. Physical fit, tool access and force calibration still need checking on the real build.

## Regenerate

Edit [`source/content.py`](source/content.py): it drives the video, captions, transcript and PDF. Then run from the repository root:

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b -t 6 --python guides/device-assembly/source/render_geometry.py -- --preview
/Applications/Blender.app/Contents/MacOS/Blender -b -t 6 --python guides/device-assembly/source/render_geometry.py -- --render
python3 guides/device-assembly/source/build_audio.py
python3 guides/device-assembly/source/encode_video.py
python3 guides/device-assembly/source/build_pdf.py
```

Needs Blender, FFmpeg, Python with Pillow and ReportLab (`pip install pillow reportlab`), the Arial system fonts and the macOS Samantha voice.

- `render_geometry.py`: stills, part cards and 97-frame motion for each step, plus the reference `.blend`. Add `--only view1,view2` to re-render selected steps. After the CAD changes, delete `assets/motion24/` so stale frames are not reused.
- `layout.py`: video frame and PDF plate layout, parts sheet, fastener and module tables, wiring sheet.
- `build_audio.py`: sentence-timed narration, captions, chapter markers and transcript. Narration is cached by sentence text in `assets/audio/`.
- `encode_video.py` and `build_pdf.py` write the outputs and record checks in `validation_video.json` and `validation_pdf.json`.

Motion frames, narration audio and layout previews are caches and are not committed.
