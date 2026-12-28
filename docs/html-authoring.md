# Authoring an interactive STEM animation

The Python standard library builds one portable HTML file containing a timeline, inline SVG player and styles. Scripts can calculate data, generate custom shapes and synchronize multiple views. The viewer needs only a modern browser. The bundled examples run on Python 3.9+.

For a controlled parameter sweep, linked equation or geometric proof, use [mathematical experiments](math-intuition.md). The timing and 1120 × 416 layout below apply to timeline animations.

## A new figure

Write a script in a project directory and run it with `PYTHONPATH="/absolute/path/to/skill" python3 figure.py`. The path must contain the `stemviz` folder. The output path must be new. No registration, interpreter installation, plugin process or server is involved.

```python
from stemviz import Animation, Arrow, GPU, Memory, Token

film = Animation("一份数据从哪里移动到哪里？", "传输示意", "合成示例 · 两个设备间转移一份载荷")
for i, (x, action) in enumerate([(265, "源设备持有"), (855, "目标设备持有")]):
    frame = film.step(action, "仅示意所有权变化，运动时长不表示实测延迟。", 2600)
    for rank, center in enumerate([265, 855]):
        frame.add(GPU(f"gpu{rank}", center-110, 100, f"GPU {rank}", w=220, h=216),
                  Memory(f"mem{rank}", center-70, 276, int(i == rank), 1, w=140))
    frame.add(Arrow("route", 392, 216, 728, 216),
              Token("payload", x, 216, "X", color="teal"))
film.save("figure.html")
```

A script is an ordinary local program with the caller's permissions. Review it before running it. The CLI accepts data only. It never imports user Python files. Do not pass secrets or private materials without considering that source text and every scenario are embedded in the output.

## Build from the mechanism

1. Identify the quantity, state change or relationship the reader wants to understand. Choose a source and testable invariants. Name what each spatial position, color and length encodes.
2. Calculate the states in Python and derive all labels from those states. Use `film.variant("Top-2")` before a series of steps to add a parameter choice. Variants are precomputed. Switching scenarios keeps the step index when possible. Align step meanings across variants.
3. Add a complete target state per step with `film.step(label, note, ms=2200, tween=650)`. The duration includes the transition. Use integer milliseconds, `0 <= tween < ms`. The first step has no incoming transition. Omitting tween gives a zero first transition and at most 650 ms on later steps. The last state holds for `ms - tween`. For a 2 s final hold after a 600 ms transition, use 2600 and 600.
4. Reuse an ID to move or resize the same object. An absent ID disappears. A new object fades in or starts at explicit coordinates with `start={"x": 200, "y": 140}`. Positions, dimensions, radius and opacity ease between states. Text and color switch discretely. For an arc add `arc=-50` to a moving object for a 50-unit upward offset at mid-transition. Use intermediate states for more complex paths. Use `tween=0` for hard cuts. Preserve identity across views with explicit suffixes such as `W.table` and `W.memory`. A reference or a view of the same object must not silently double the count.
5. Verify the source program, rendered file, controls and final numbers. For dense scenes, split or change the grouping before shrinking text. Keep the first state informative and leave a readable final hold.

### Coordinates and styling

The SVG viewBox is 1120 × 416, with x increasing to the right and y down. The title, step caption, controls, disclosure badge and expandable source live outside the canvas. Reserve roughly 32 units at the edges. Use an 8-unit grid, 12–20 units between objects, 18–24 for labels and 14–16 for supporting numbers. Keep labels short, put explanations in the note. Preserve orientation, baseline and units across comparisons.

Use one theme across a series. The default canvas is warm beige (`paper`, `#f5f3ee`). Use `page` for the surrounding page and `bg` for inset panels. Use `ink`, `muted`, `line` and `track` for type and structure. Entity colors are `blue`, `teal`, `amber`, `violet`, `rose` and `cyan`. Append `Soft` for tinted fills. Keep the same color and label for each quantity in related figures. Use `mono=True` for aligned numbers. Follow [the visual vocabulary](visual-vocabulary.md) for semantic roles.

For a static SVG, `from stemviz import palette` gives you the matching hex colors via `palette()["paper"]`, `palette()["ink"]` and the other roles. For a dark series, set `theme="dark"` on every Python figure, use `--theme dark` for CLI renders and use `palette("dark")` for static artwork. The [shared palette](../stemviz/palette.json) is embedded during generation. Readers can switch themes locally without changing subsequent exports.

### Component reference

Pass primitives or generators to `frame.add(...)` in paint order. IDs must be unique within the frame. Each component's first argument is its ID.

| Component | Geometry and semantics |
| --- | --- |
| `Tensor(id, x, y, values, cell=46, height=38, selected=None)` | Rectangular list of rows, anchored top left. Select cells using a set of zero-based (row, column) pairs. |
| `GPU(id, x, y, label, w=180, h=150)` | Stationary enclosure with a 46-unit header. Draw payloads separately. |
| `Memory(id, x, y, used, capacity, w=144, h=12)` | Occupancy bar with positive capacity. Add a visible label explaining the units and what is counted. |
| `Token(id, x, y, label, color="blue", w=98, h=40)` | Centered payload. Use `transit=True` for a colored dot during transfers through dense paths. |
| `Arrow(id, x, y, x2, y2, color="muted", thick=2)` | Directed link. Leave clearance for the arrowhead. |
| `Text(id, x, y, text, size=18, limit=None)` | Centered by default. Set `anchor="start"` for left alignment. `limit` sets a maximum measured width. |
| `Rect(id,x,y,w,h)`, `Circle(id,x,y,r)`, `Line(id,x,y,x2,y2)`, `PathShape(id,d)` | Top-left rectangle, centered circle, line and arbitrary SVG path. Use `fill`, `stroke`, `thick`, `opacity` and `hint` where applicable. Use `x` and `y` on paths to translate without changing their geometry. |

For more components, write a generator yielding primitives with stable IDs. See [the implementation](../stemviz/__init__.py). Use [GRPO](../examples/grpo.py) for shared calculations, [FSDP](../examples/fsdp.py) for sharding and [MoE](../examples/moe.py) for sparse selection.

### Playback and verification

Open the file directly. It plays once unless reduced motion is enabled or the URL ends in `#paused`. Step buttons land on settled states. Use Space, Left, Right and Home, or the slider, loop and speed controls. Use the source button to inspect assumptions. In a narrow window, zoom and pan the canvas. For capture, `window.stem.seek(1250)` pauses and draws the state at 1250 ms. `window.stem.duration` and `window.stem.time` are in milliseconds.

Run `node "$skill/scripts/verify-html.mjs" figure.html` with a local Chromium, Chrome or Edge executable. Set `STEM_BROWSER` to its absolute path if needed. The checker requires the matching player version. It opens a temporary file in a fresh headless profile. The footer button runs the same check in the current browser.

- Checks include duplicate IDs, invalid durations and tween lengths, timeline boundaries, SVG bounds, label width limits and pairwise text overlaps. Failures return nonzero. Layout findings include scenario, step, time and IDs.
- Each transition is sampled at its start, nine interior points and completion, plus the hold endpoint. Sampling can miss short-lived collisions. The check does not assess object occlusion, contrast, text comprehension, data truth or wall-clock performance. Inspect transitions and both themes visually. Verify arithmetic in Python tests.
