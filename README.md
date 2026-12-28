# STEM Visualizer

**A general-purpose plugin for beautiful, precise STEM illustrations and interactive explanations.** Show how frequency changes the spacing between wave crests, why a geometric relationship holds, or how data moves between devices.

![A selection of STEM illustrations showing mathematical and physical relationships](docs/assets/stem-showcase.svg)

Use the [standalone Agent Skill](SKILL.md) to turn a question and a source into a visual explanation, or author a figure yourself in Python or JSON. Each interactive figure is a **single offline HTML file** with inline SVG. Readers can open it in a browser without installing anything. GIF rendering and the DeepSeek Harness adapter are optional.

[Install with AI](#install-with-ai) · [Animated examples](#animated-examples) · [Try the gallery](#try-the-gallery) · [Manual setup](#use-the-agent-skill) · [Author in Python](docs/html-authoring.md) · [Design a math experiment](docs/math-intuition.md)

## Install with AI

Copy **one** prompt into a coding agent that can run local commands and load Agent Skills. Your agent handles the setup and gives you an HTML demo to open.

```text
Install https://github.com/zzhaobh/stem-visualizer as a standalone Agent Skill.
Follow INSTALL_FOR_AI.md in the repo. Prefer this project's skills directory,
otherwise use your personal skills directory. Preserve existing installations.
Run the offline demo, share its file path and confirm whether you can see the skill.
```

**中文安装指令**　复制下面这段话发给你的 AI 编程助手即可。

```text
请帮我安装 https://github.com/zzhaobh/stem-visualizer 的独立 Skill。
按仓库里的 INSTALL_FOR_AI.md 自动完成安装。优先安装到当前项目，
如果不支持项目级安装，就用你自己的用户级技能目录。保留已有安装和本地修改。
运行离线示例，发给我 HTML 文件链接，并告诉我你是否已识别这个 Skill。
```

The [installation guide for agents](INSTALL_FOR_AI.md) uses Node.js 20+ to export the skill. Python 3.9+ enables custom scenes. The default setup skips npm installs, native GIF dependencies and DSH configuration.

## Animated examples

| [Wavelength](examples/waves.py) | [Attention](examples/math_gallery.py) |
| --- | --- |
| ![At 4 m/s the lower wave doubles in frequency, halving the gold crest spacing from 4 m to 2 m.](docs/assets/waves.gif) | ![A query rotates between two opposite keys. The blue output passes through 3 when the query is vertical.](docs/assets/attention.gif) |
| Keep the wave speed fixed. As frequency rises from 1 to 2 Hz, how many cycles fit in the same 8 metres? | Watch the blue dot on the lower scale. When the query is perpendicular to both keys, the two values get equal weight. |

**[Mixture of experts](examples/moe.py)** · Follow the blue token T0. Its two highest scores select E0 and E3. The router normalizes just those scores, then sends a copy to each selected expert. Three tokens produce six assignments.

![Three tokens select two experts each. T0 reaches E0 and E3, whose outputs are weighted by 0.73 and 0.27.](docs/assets/moe.gif)

These GIFs preview the Python examples. To drag a wave crest, rotate the query or switch the router to Top-1, run the commands below from the checkout with Python 3.9+ and open the resulting HTML files in a browser. Use fresh filenames.

```sh
python3 -I examples/waves.py waves.html
python3 -I examples/math_gallery.py attention attention.html
python3 -I examples/moe.py moe.html
```

## Try the gallery

From the repository root, run this with Python 3.9+ and the standard library. Choose a fresh output directory.

```sh
python3 -I examples/math_gallery.py all math-lab
```

Open **`math-lab/index.html`** in a browser. In the first experiment, keep one answer's score and the group mean fixed. Pull two other scores apart. As each unit on the ruler grows longer, the same distance spans fewer units. Click the denominator to see which length changed, then expand the geometric proof.

The eight examples use Chinese labels and synthetic inputs. Each HTML file also works on its own.

## Use the Agent Skill

For manual setup, run the exporter from a reviewed checkout with Node.js 20+ and the parent skills directory recognized by your agent.

```sh
node scripts/export-skill.mjs /absolute/path/to/project/.agents/skills
```

The exporter creates a standalone `stem-visualizer/` snapshot. It leaves existing installations, profiles and packages untouched. For personal use, supported locations include `"$HOME/.codex/skills"` and `"$HOME/.dsh/skills"`. To upgrade, export to a staging folder and compare with your local copy. See [installation guidance](INSTALL_FOR_AI.md).

Give the agent a question, the relevant source or equation, and what the reader should be able to predict.

> Use STEM Visualizer to explain how frequency affects wavelength at a fixed wave speed. Plot two cycles at the starting frequency. Keep the distance axis fixed as I change frequency. Mark one wavelength between adjacent crests, link it to λ = v/f, and check that doubling frequency halves the wavelength. Deliver the editable Python script and an offline HTML figure.

## Choose a visual form

| Reader's question | What to draw | Starting point |
| --- | --- | --- |
| What changes when I vary one quantity? | Keep a common scale and link the equation to a draggable point or length. | [Measurement and geometry](docs/math-intuition.md) |
| How does a signal cross a threshold? | Place readings, the threshold and the decision rule side by side. | [Temperature alarm storyboard](examples/charts.json) |
| Where does each item go? | Track its identity through a split, transfer or merge. | [Spark key grouping](examples/spark.json) |
| How does a system share its resources? | Show ownership and occupancy together as devices exchange data. | [Device memory animation](examples/fsdp.py) |

Use the [visual vocabulary](docs/visual-vocabulary.md) to keep color, shape and motion consistent. The default [palette](stemviz/palette.json) gives HTML figures, GIFs and previews the same warm beige canvas, blue-gray text and indigo, teal and burnt orange accents. For a dark series, select `theme="dark"` in Python and `--theme dark` in the CLI. For a Markdown article, embed an SVG or a short GIF with descriptive alt text and link to the source. Choose a frame that still makes the key relationship visible when paused.

## Author an animation in Python

Write an original scene with the bundled `stemviz` library or adapt a working example. Use a fresh output filename for each run.

```sh
python3 -I examples/grpo.py grpo.html
python3 -I examples/fsdp.py fsdp.html
```

| Editable example | Experiment | Verify |
| --- | --- | --- |
| [GRPO](examples/grpo.py) | Compare three reward distributions at the normalization step | The same reward can have different advantages. The equal-reward case gives zero with the chosen epsilon. |
| [FSDP](examples/fsdp.py) | Switch between two and four GPUs | Full parameters are gathered twice with resharding enabled. Compare rank-local gradients with their shard means. |
| [MoE](examples/moe.py) | Switch between Top-1 and Top-2 | Count three or six expert assignments and inspect the weights for each token. |

The timeline player supports step navigation, scrubbing, speed, loop, light and dark themes, and a source panel for assumptions. See [Python authoring](docs/html-authoring.md) for a runnable starter, component APIs and motion timing.

## Explain a formula

Generate an individual experiment with Python. The same sampled parameter controls the drawing, readings and any expandable proof diagrams.

```sh
python3 -I examples/grpo_ruler.py grpo-ruler.html
python3 -I examples/moe_balance.py moe-balance.html
```

The [math guide](docs/math-intuition.md) includes a runnable starter, the wavelength example and all eight gallery topics. In the [Attention command](#animated-examples), replace `attention` with `softmax`, `layernorm`, `ppo`, `momentum` or `muon` and choose a matching filename. Experiments open paused and use a parameter slider. Their checks cover every sample and the author's declared numerical relationships.

## Render a storyboard

Node.js 20+ can run the CLI without installing npm packages. Use a new or empty output directory under an existing parent.

```sh
node scripts/stem-visualizer.mjs render --input examples/spark.json --output-dir "$PWD/output"
node scripts/verify-html.mjs output/animation.html
```

The [Spark example](examples/spark.json) maps five records to four locally combined packets. It illustrates key grouping, with counts spark 2, data 2 and ai 1. Its partition mapping is synthetic. Try [diagrams](examples/explanation.json), [charts](examples/charts.json) or the [Mermaid, PlantUML, D2 and Vega subsets](docs/dsl-contract.md). Imports reveal a fixed graph or chart. An arrow alone does not establish data movement or causality.

Run `node scripts/stem-visualizer.mjs --help` for options. Use `plan --brief TEXT` to choose a representation, `audit --input design.json` for the static relation and lifecycle review, `compile` for DSL import, and `validate` for the storyboard structure and verbatim evidence check. These checks cannot determine scientific truth.

## Check a figure

Use the footer check or run the CLI with Node.js 20+ and a local Chrome, Chromium or Edge. Set `STEM_BROWSER` to the browser executable if needed.

```sh
node scripts/verify-html.mjs grpo.html fsdp.html moe.html
node scripts/verify-html.mjs grpo-ruler.html moe-balance.html attention.html waves.html
```

The checker uses a temporary browser profile to find text overlaps, out-of-bounds labels and timing issues. Inspect the figure at its intended reading size. Cover the result digits and ask whether the drawing still explains the direction of change. Verify the arithmetic and assumptions against the source.

## Optional GIF and DSH paths

For a bounded storyboard, use `render --format gif` to get a GIF, overview, scene posters and decoded metrics. The Python interpreter flags and `--engine` imply GIF for backward compatibility. Use `doctor --engine charts` for Matplotlib and Celluloid or `doctor --engine manim` for Spark. See [isolated environments](docs/environment.md). Python-authored HTML figures do not go through the GIF renderer.

The optional [DSH adapter](assets/stem-visualizer.md) retains its bundled skill, `gif_creator` Host tool, session storage, revision checks, managed cancellation and publication. It accepts bounded inputs and invokes fixed GIF renderers only. The independent skill uses ordinary files and the caller's permissions.

## Development

```sh
npm ci --ignore-scripts
npm test
npm run test:python
npm run test:browser
```

The browser suite uses Playwright Core with a local browser and disables page network access. See [contributing](CONTRIBUTING.md) for native GIF tests. MIT licensed. Third-party libraries and system fonts retain their own licenses.
