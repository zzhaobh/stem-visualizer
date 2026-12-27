# Optional GIF environments and native prerequisites

These instructions apply only to fixed GIF renderers. The HTML authoring library uses the Python standard library and HTML storyboards run in Node.js.

The standalone skill and optional plugin ship the same renderers, direct Python requirements and setup scripts. Run these commands from the directory containing the scripts. It does **not** include Python interpreters, wheels, native libraries or fonts. No postinstall hook runs package managers.

Choose `charts` for diagrams and charts or `manim` for Spark. Check only the engine you need. For an existing environment, pass `--python /absolute/path/to/python` for charts or `--manim-python /absolute/path/to/python` for Spark to both `doctor` and `render`. The CLI checks these flags first, then `STEM_GIF_PYTHON` / `STEM_GIF_MANIM_PYTHON`, then the cache manifest.

```sh
node scripts/stem-visualizer.mjs doctor --engine charts
# If missing, preview the commands and downloads
node scripts/setup-python.mjs --engine charts --dry-run
# Once authorized, set up only the selected environment and check it
node scripts/setup-python.mjs --engine charts
node scripts/stem-visualizer.mjs doctor --engine charts
```

Use `all` to check or set up both. The cache retains its original name for compatibility. Environments live outside the installed package:

- macOS: `~/Library/Caches/dsh-stem-gif-creator/`
- Linux: `${XDG_CACHE_HOME:-~/.cache}/dsh-stem-gif-creator/`
- Windows: `%LOCALAPPDATA%/dsh-stem-gif-creator/`
- Override: `DSH_STEM_GIF_HOME` (absolute canonical path recommended).

Separate `charts` and `manim` venvs avoid NumPy/Matplotlib version conflicts. `runtime.json` records their interpreter paths. Explicit plugin config `python`/`manimPython` overrides discovery. Do not publish runtime.json or copy venvs between machines.

## Python

Preferred: an already installed [uv](https://docs.astral.sh/uv/) creates ordinary CPython3.12 environments; it may download CPython. Without uv the helper requires an ordinary `python3` version3.11/3.12 with venv/pip. If only DSH's signed interpreter is available, install an ordinary toolchain after permission, not packages into the signed runtime. Direct requirements are pinned; transitive versions are resolved by pip/uv, not fully locked. Offline/wheelhouse installation is not provided in v0.1.

## Native dependencies — propose, do not run automatically

Manim's Cairo backend needs Cairo/Pango/pkg-config and a suitable CJK font. Common commands below are suggestions requiring user approval:

macOS/Homebrew:
```
brew install cairo pango pkg-config ffmpeg
```

Debian/Ubuntu:
```
sudo apt-get install libcairo2-dev libpango1.0-dev pkg-config ffmpeg fonts-noto-cjk python3-venv python3-dev build-essential
```

FFmpeg CLI is useful for diagnostics; the current native backend encodes via Manim/PyAV. Windows native dependency setup follows [Manim installation documentation](https://docs.manim.community/en/stable/installation.html); the helper does not automate it, and native Windows rendering is not yet verified.

Diagram font search includes installed Apple, Linux Noto/WenQuanYi and Windows YaHei fonts. Set `GIF_CREATOR_FONT` to a font file when autodetection fails. Manim uses installed Pango font families: Noto Sans CJK SC, Noto Sans SC, Microsoft YaHei, WenQuanYi Zen Hei, Hiragino Sans GB, Heiti SC. Set `GIF_CREATOR_MANIM_FONT` to an installed family. Fonts are never bundled; missing glyph/layout coverage must fail rather than silently replace text.

## Verification

`node scripts/stem-visualizer.mjs doctor --engine charts|manim|all` checks imports and the renderer's font selection. It exits with status 1 if a selected engine fails. A real render still needs to verify glyph coverage. The plugin helper `node scripts/doctor.mjs` checks both cached environments. A partial charts-only installation can still render diagrams/charts. For native tests, supply the appropriate interpreters via `GIF_CREATOR_TEST_PYTHON` and `GIF_CREATOR_MANIM_PYTHON`. For Python Manim tests set `MANIM_RENDER_TEST=1`. Do not run chart native tests with a Manim-only venv and then claim chart dependencies are broken.

Current native evidence is macOS only. Cross-platform path/plan logic can be unit-tested, but does not certify Linux/Windows toolchain installation or live DSH activation.
