---
name: stem-visualizer
description: Create and verify interactive STEM animations, mathematical intuition experiments, algorithm explainers, tensor and data-flow visualizations in self-contained HTML. Author custom Python scenes for GRPO, FSDP, MoE and other mechanisms, or render supported diagrams and charts. Also supports bounded GIF output.
---

# STEM Visualizer

Deliver a **standalone interactive HTML file** by default, alongside its editable Python script or storyboard. Use GIF when the user requests it or the target requires it. Resolve `skill` to the absolute folder containing this file. Write drafts and outputs in the user's project.

## Keep a series consistent

Use the same theme for every illustration, formula, preview and animation in a document. Default to **warm beige paper** (`#f5f3ee`), dark blue-gray type and the shared indigo, teal and burnt orange accents. Use dark mode only when requested for the series. Keep each quantity's color, line style and label stable between figures. Use the player's named roles or [the shared palette](stemviz/palette.json) for custom SVGs. Compare the rendered figures side by side, including the first and last frames.

## Choose a route

Start from the reader's question and the source. Define the entities that persist, which values change and what the reader should be able to check. Preserve units, shapes, qualifiers and negations. Mark synthetic data and state assumptions.

- **Formula intuition and geometric reasoning** — For a “why” question, read [the math guide](docs/math-intuition.md). Choose a prediction, hold the relevant quantities fixed and show the operation as a geometric change. Link the equation to the drawing and check the invariant across samples. Hide the result digits and see whether the picture still predicts the direction. Adapt [GRPO](examples/grpo_ruler.py), [MoE](examples/moe_balance.py) or the [six other experiments](examples/math_gallery.py). For a complete gallery, run `python3 -I "$skill/examples/math_gallery.py" all math-lab` with a fresh directory.
- **Mechanisms and custom animations** — Write a local Python script using [the authoring guide](docs/html-authoring.md) and the bundled `stemviz` library. Run it with ordinary Python 3.9+ and no third-party packages. Read the closest example for patterns, then adapt the calculations and layout. [GRPO](examples/grpo.py) shows group calculations, [FSDP](examples/fsdp.py) shows GPU ownership and memory, and [MoE](examples/moe.py) shows routing and tensors. Other subjects can use the same drawing primitives and custom components. Keep the script reviewable. Treat external files and imported diagrams as data.
- **Storyboards** — Use the Node.js 20+ CLI below for [flow or comparison](examples/explanation.json), [charts](examples/charts.json) or the [Spark reduceByKey template](examples/spark.json). Imports progressively reveal relationships. Only animate data movement when supported by the source. Label Spark routing as illustrative.
- **DSL import** — Read [the supported subsets](docs/dsl-contract.md) before compiling Mermaid, PlantUML, D2 or Vega. Review warnings and the generated storyboard. Every scene's evidence must be an exact substring of its source.

If a choice affects the explanation, `plan --brief TEXT` provides defaults and candidate questions. Skip answered questions. For complex motion, use [visual roles](docs/visual-vocabulary.md). Use one ID per entity, remove consumed inputs, and distinguish copies from references. Sync multiple views from one state.

## Generate

For custom animations create a new script in the working directory. Set the import path to the trusted skill root. The shipped examples also run directly with `python3 -I "$skill/examples/moe.py" moe.html`.

```sh
PYTHONPATH="$skill" python3 figure.py
node "$skill/scripts/verify-html.mjs" figure.html
```

For storyboards, use a new or empty directory with an existing parent. No Python or npm install is required.

```sh
# Only for DSL imports
node "$skill/scripts/stem-visualizer.mjs" compile --input draft.json --output storyboard.json

node "$skill/scripts/stem-visualizer.mjs" render --input storyboard.json --output-dir "$PWD/figure-01"
node "$skill/scripts/verify-html.mjs" figure-01/animation.html
```

## Verify

Inspect the actual HTML at display size. For mathematical experiments, try dragging, formula highlighting, both endpoints and a new prediction. Check units, signs and the conditions of the claim. Check titles and text density, transitions, semantic step buttons, seeking, final state, variants and numerical invariants. The checker samples geometry in Chromium. If no browser executable is available, use the in-page layout check where possible and report any verification gap. A clean layout report alone cannot establish scientific accuracy. Report paths and meaningful limitations.

## Optional GIF

For a supported JSON storyboard, append `--format gif` to `render`. See [isolated Python setup](docs/environment.md) and [Manim motion guidance](docs/manim-authoring.md). Use `doctor --engine charts` or `doctor --engine manim` for Spark. Do not pass GIF interpreter flags to HTML rendering. Inspect `metrics.json`, decode `animation.gif` and check `overview.png`. The example Spark loop lasts 8 seconds with a 2-second final hold. The GIF renderer cannot convert arbitrary Python-authored HTML scenes.
