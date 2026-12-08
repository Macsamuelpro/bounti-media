# Rebuilding the batch3 toolchain in a fresh container

S = any scratch folder. Everything below was run on 2026-12-08 after the container was replaced.

1. Python: `python3 -m venv S/venv && S/venv/bin/pip install opencv-python-headless numpy pillow resvg_py onnxruntime scipy soundfile librosa`
2. Code: copy `skills/bounti-video-editor/scripts/{captions,grade,transitions,cards,camera}.py` to `S/editkit/`, `scripts/fx.py` to `S/`,
   `scripts/segmask.py` to `S/v3/`, `video/ugc/dev3d.py`, `video/ugc/ugc_projects.py` and all of `video/ugc/batch3/*.py` + `ugc_chain3.sh` to `S/`,
   `video/v7/web/bounti_logo.png` to `S/v3/gfx/`, `video/ugc/batch3/music/*.mp3` to `S/ugc/music3/`.
3. Assets (GitHub / npm only):
   - `git clone --depth 1 https://github.com/GregorR/rnnoise-models S/lib/rnn/rnnoise-models`
   - `git clone --depth 1 https://github.com/wyzowl/sfx-kit S/lib/sfx-kit`
   - u2net: `https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx` to `S/models/`
   - yunet: `https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx` to `S/models/yunet.onnx` (the github.com/raw URL gives an LFS pointer)
   - icons: `npm pack lucide-static` in `S/lib`, extract into `S/lib/icons`
   - fonts: sparse clone of google/fonts into `S/lib/gfonts` with `ofl/<family>` for every caption family; Luckiest Guy is under `apache/luckiestguy`, copy its ttf to `S/lib/fonts/`
4. Clips: `S/venv/bin/python S/ingest3.py video/ugc/to-edit`, then split `ugc/UGCK` into UGCK1/2/3 (clips 1-4, 5-8, 9-12, renumbered c1-c4),
   and copy `batch3/pieces_<ID>.json` to `S/ugc/<ID>/pieces.json`.
5. Live screens: serve `Bounti/docs/design/export` on 127.0.0.1:8765, then in a copy of `video/ugc/live`: `node rec.js <name>` and `python live.py <name>`
   for browse_feed find_claim missions_detail m_visit watch partner_create signup, `node drec.js` for d_landing d_feed d_missions.
   Copy `rec/<name>.mp4` to `S/ugc/live/` with a json of {end, events, crop} from `rec/<name>/meta.json`.
   Recording speed varies by machine: compare event times with the saved json and shift the windows in ugc_projects3.py
   (2026-12-08: missions_detail ran 1.24 s later, windows moved from 10.4 to 11.64).
6. Render: `bash S/ugc_chain3.sh <IDs>` (two chains in parallel on 4 cores). Output: `S/final/ugc3_lv` (two-pass -14 LUFS).
