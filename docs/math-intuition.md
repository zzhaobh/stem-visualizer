# Designing a mathematical explanation

Start with one prediction a reader could make about an unfamiliar input. Hide the result digits. The drawing should still give a reason for that prediction. A static comparison can suffice. Use an interactive sweep when varying a parameter is itself informative.

## Storyboard before drawing

1. Write the claim and its conditions. Choose a quantity to vary, name what must stay fixed, and find a boundary case that could disprove an overgeneralization.
2. Give the operation a visible meaning. Subtraction can be signed displacement, division can measure distance in new units, squaring a length can give area, a dot product with a unit vector can give a signed projection. Preserve the norm factor for a general vector. Label the scale and units.
3. Invite a prediction, then let the reader manipulate one cause. Link the equation, geometry and numerical readout to the same sample. Use position and text alongside color. Put an optional derivation behind a disclosure.
4. Give a fresh question and a reveal with reasoning. Try to answer with the result hidden. Check endpoints, symmetry, limiting behavior and the claimed invariants independently of the display rounding.

For example, changing a GRPO group from [1, 0, .5, 1] to [1, 1, .5, 1] simultaneously changes mean and spread. That illustrates group dependence. To explain the denominator, hold the third reward and mean fixed using [½+d, ½−d, ½, 1]. The signed distance stays −⅛, while the squared population standard deviation is 3/64+d²/2. First show how many units span the fixed distance. Then show the squared deviations as areas. A final right triangle explains the increasing sum of squares. Distinguish the variance convention and ε placement from the source algorithm.

## Working examples

From the skill root, use a fresh output file. These programs need only Python 3.9+.

```sh
python3 -I examples/grpo_ruler.py grpo-ruler.html
python3 -I examples/moe_balance.py moe-balance.html
python3 -I examples/math_gallery.py attention attention.html
python3 -I examples/waves.py waves.html
# Generate the eight ML experiments and open math-lab/index.html. Use a new directory.
python3 -I examples/math_gallery.py all math-lab
node scripts/verify-html.mjs grpo-ruler.html moe-balance.html attention.html waves.html
```

| Script or gallery argument | What the reader can infer | Check or limitation |
| --- | --- | --- |
| [waves.py](../examples/waves.py) | Doubling frequency halves the gap between crests | Fix speed at 4 m/s and compare snapshots over the same 8 m. |
| [grpo_ruler.py](../examples/grpo_ruler.py) | A longer unit gives fewer units for the same distance | Mean and third reward fixed. Use group population SD plus ε. |
| [moe_balance.py](../examples/moe_balance.py) | A convex combination lies on the segment between the outputs | Hold the selected experts fixed. Expert outputs need a common linear projection. Queue positions do not represent vectors. |
| [attention](../examples/math_gallery.py) | Rotating Q changes projections, weights and output | Opposite unit keys, fixed norm, two scalar values. |
| softmax | Temperature moves a probability vector through a simplex | Weights sum to one. A common shift leaves the point unchanged. |
| layernorm | Recentering removes a shared shift | ε is inside the square root. Fixed affine parameters. |
| ppo | The two advantage signs give opposite plateaus | The lower envelope is a maximization objective for one sample. |
| momentum | Passing zero can precede settling by many iterations | Scalar quadratic, fixed learning rate. |
| muon | The ideal orthogonal factor maps the unit circle to a circle | Full-rank diagonal case. Finite Newton–Schulz steps and optimizer scaling need their own model. |

The same idea applies to systems pictures. For [FSDP](../examples/fsdp.py), keep a fixed model and track shard identities. Contrast per-rank resident weight volume W/N with W during all-gather. The total unique weights remain W. Peak device memory needs more information.

## Make a new experiment

Copy the closest script or use this minimal example with the skill directory on PYTHONPATH. The Python source computes 51 samples. One unit grows while the measured distance stays fixed.

```python
from stemviz import Circle, Line
from stemviz.mathviz import Experiment, NumberLine

lab = Experiment("一段路能量出几格？", "测量", "固定长度为 4 米，单位从 1 米变到 2 米。",
    question="绿色的一格变长，蓝点会向哪边移动？", control="一格的长度", height=210,
    terms={"n": ("n", "格数", "blue"), "d": ("d", "路长", "amber"), "u": ("u", "单位", "teal")},
    equation=["n", "=", ("d", "u")],
    challenge=("如果路和单位都加倍呢？", "格数不变，分子和分母同时乘了 2。"))
axis = NumberLine(60, 600, 0, 4)
for i in range(51):
    u = 1+i/50
    n = 4/u
    s = lab.sample(f"{u:.2f} m", dict(n=f"{n:.2f}", d="4 m", u=f"{u:.2f} m"),
                   "上方两段用米表示。下方蓝点表示测得的格数。")
    s.add(Line("road", 60, 40, 600, 40, stroke="amber", thick=5, term="d"),
          axis.bracket("unit", 80, 0, u, stroke="teal", thick=3, term="u"),
          axis.axis("count", 146, [0, 1, 2, 3, 4]),
          Circle("result", axis(n), 146, 10, fill="blue", term="n", drag=True))
    s.check("distance", n*u, 4)
lab.save("measure.html")
```

- Each view is 660 SVG units wide. Set the height per view. Reuse [drawing primitives](html-authoring.md) and the same IDs, order, types and attribute names across samples. To hide a mark in some samples, set opacity on every sample and use zero when hidden. Only the changing attributes get per-sample columns. The file contains all samples.
- `NumberLine(left, right, low, high)` maps values to x coordinates. `Plane(x, y, scale)` maps a 2D coordinate to screen space with equal axis scales and y pointing up. It also draws vectors, ellipses and sampled curves. `square` uses absolute length, `softmax` accepts positive temperature and `barycenter` requires a convex combination. See [mathviz.py](../stemviz/mathviz.py).
- Terms map IDs to (symbol, description, color). A pair of term IDs in the equation renders a fraction. Mark related shapes with `term="…"`. Set `drag=True` on a point whose position identifies the parameter uniquely. The pointer snaps to the closest precomputed position. The slider supports keyboard use and precise values.
- Declare `lab.detail(key, title, explanation, height)` before sampling. Add the proof drawing at every state via `s.panels[key].add(...)`. Each proof has a synchronized control. Use `initial` for the starting index. Experiments wait for interaction. The demonstration advances through the samples in parameter order.
- `s.check(name, actual, expected, tolerance=1e-9)` checks finite scalar values using relative and absolute tolerance at generation. Derive the reference independently, for example comparing a plotted length ratio with the analytical result. The browser checks the stored pairs and SVG bounds, overlap and label widths for every state, including collapsed views. Use `window.stem.select(i)`, `window.stem.index` and `window.stem.verify()` for reproducible inspection. The browser cannot infer an omitted invariant or establish understanding.

## Design references

[3Blue1Brown](https://www.3blue1brown.com/lessons/linear-transformations/) uses the destinations of basis vectors to explain a matrix. [Mathigon](https://mathigon.org/course/triangles/pythagoras) illustrates area preservation by rearrangement. [Distill](https://distill.pub/2020/communicating-with-interactive-articles/) describes linking notation to visual explanations. [Kim et al.](https://idl.cs.washington.edu/files/2017-ExplainingTheGap-CHI.pdf) studied prediction and self-explanation in data tasks. Test transfer with a new question for the intended audience.
