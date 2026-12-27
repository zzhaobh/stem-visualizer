# Contributing

Use Node.js 20+ and Python 3.9+ for HTML. Install development dependencies with `npm ci --ignore-scripts`. Run `npm test`, `npm run test:python` and `npm run test:browser`. The last command runs exported examples in an offline browser. Use `STEM_BROWSER` for a nonstandard Chromium executable and `STEM_TEST_PYTHON` for an alternate Python.

Native GIF tests require separate chart and Manim interpreters plus a CJK font. Set `GIF_CREATOR_TEST_PYTHON` and `GIF_CREATOR_MANIM_PYTHON` for `npm test`. Run `python -m unittest discover -s tests -p test_renderer.py` in the chart environment and `MANIM_RENDER_TEST=1 python -m unittest discover -s tests -p test_manim_backend.py` in the Manim environment. See [environment setup](docs/environment.md).

The standalone entry is `SKILL.md`. Keep CLI and Host behavior aligned through the shared core. The optional DSH adapter has separate instructions in `assets/stem-visualizer.md`. Update the allowlist in `scripts/export-skill.mjs` when adding resources, then test from a fresh export outside the checkout.

Changes to schema.js must remain compatible with CLI, Host, renderer and storage. Test source preservation, bounds, cancellation and actual GIF duration. Do not remove hard semantic assertions to obtain green tests. New DSL syntax must preserve meaning or fail explicitly; no evaluation/import/network loading.

New STEM templates should use docs/visual-vocabulary.md, stable anchors, identifiable entities, a clear focal event and a readable final hold. Synthetic content must be labeled. No claim of Linux/Windows/GPU or live DSH activation verification from macOS unit tests.

To refresh the three README loops, run `node docs/previews.mjs` with the browser test prerequisites and FFmpeg on PATH. It samples the offline examples, checks geometry and replaces the GIFs in `docs/assets/`. Review the decoded frames, especially the two frequency endpoints and the MoE dispatch. The standalone skill excludes these previews and their build tools.

Never commit credentials, virtual environments, runtime manifests, private profile paths, local logs or system fonts. Source, original artwork and contributions are MIT licensed; retain third-party licensing where relevant.
