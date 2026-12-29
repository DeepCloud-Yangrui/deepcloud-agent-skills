# Output specification

## Canvas

- Storyboard and candidates use portrait `9:16`.
- Release files are normalized to `1080x1920` RGB PNG.
- Normalization applies EXIF orientation and deterministic Lanczos resampling.
- Exact 9:16 sources resize directly. A non-exact portrait source is accepted only with an explicit 9:16 safe-crop box approved against that source file's SHA-256. Landscape and implicit center crop are refused.
- Keep captions outside the image. Only `scene_native_text` declared in the storyboard may appear inside the scene.

## Release gate

`package_release.py` reads the v7 state and refuses to package when any design approval has changed, any segment is unresolved, any latest candidate is unaccepted, a source file is missing, or the target directory is non-empty. Every shot must have a 1–48 character caption synchronized with its storyboard row, plus visible acceptance criteria. The project must contain a release notice that explicitly includes `AI` and `虚构`. It writes files in storyboard order as `001-SHOT.png` plus `manifest.json`, including captions, source hashes, safe-crop records and the notice.

```powershell
python scripts/normalize_candidate.py input.png output.png
python scripts/package_release.py PROJECT_DIR RELEASE_DIR
```
