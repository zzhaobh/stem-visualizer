"""Two fixed synthetic expert outputs, one convex combination."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stemviz import Circle, Line, Text
from stemviz.mathviz import Experiment, NumberLine, Plane, barycenter


def build():
    lab = Experiment("两个专家能把结果推到线段外吗？", "MoE  /  加权合并",
        "Shazeer et al. §2 · https://arxiv.org/abs/1701.06538\n"
        "固定输入与两个入选专家。输出是二维合成向量，只展示归一化权重下的合并。"
        "端点是极限情形。省略后续残差和其他层。",
        question="拖动蓝色合并点，观察权重。两个专家各占一半时，合并点会在哪里？",
        control="专家 3 的权重", initial=27, height=394,
        terms={"y": ("y", "合并结果", "blue"), "a": ("(1−t) E₀", "专家 0 的权重", "teal"),
               "b": ("t E₃", "专家 3 的权重", "amber")},
        equation=["y", "=", "a", "+", "b"],
        challenge=("如果路由器换掉了其中一个专家，结果还受这条线段约束吗？",
                   "入选集合改变，端点也会变。新结果受新线段约束。若固定三个非共线专家，非负且和为 1 的权重可以覆盖整个三角形。"))
    lab.detail("extend", "为什么权重不能为负？", "从 E₀ 出发，沿 E₃ − E₀ 走全程的 t 倍。"
        "当 0 ≤ t ≤ 1，结果留在线段内。虚线演示放宽约束的反例。若 t = 1.25，另一个权重为 −0.25，结果就越过了 E₃。", 200)
    plane = Plane(56, 265, 62)
    left, right = (1, 1), (9, 3)
    a, b = plane(*left), plane(*right)
    scale = NumberLine(a[0], b[0], 0, 1)
    for i in range(101):
        t = i/100
        x, y = barycenter([left, right], [1-t, t])
        p = plane(x, y)
        s = lab.sample(f"t = {t:.2f}", dict(y=f"({x:.2f}, {y:.2f})", a=f"{1-t:.0%}", b=f"{t:.0%}"),
            f"从 E₀ 向 E₃ 走全程的 {t:.0%}。" + ("权重相等，蓝点正好落在中点。" if i == 50 else
            "两项权重非负且和为 1，蓝点始终在线段上。"))
        s.check("point on segment", (x-1)/8, (y-1)/2)
        s.check("geometric fraction", (p[0]-a[0])/(b[0]-a[0]), t)
        s.add(Text("title", 26, 26, "输出向量空间", weight=700, anchor="start"),
              Text("sub", 452, 26, "同一个输入 · 两个固定专家", color="muted", anchor="end", size=16))
        for j in range(4):
            s.add(Line(f"grid{j}", 56, plane(0, j)[1], 634, plane(0, j)[1]),
                  Text(f"tick{j}", 33, plane(0, j)[1], j, color="muted", size=15))
        s.add(Line("segment", *a, *b, stroke="muted", thick=3),
              Line("guide", *p, p[0], 324, stroke="blue", dash="4 4", term="y"),
              Circle("left", *a, 15, fill="teal", term="a"),
              Circle("right", *b, 15, fill="amber", term="b"),
              Text("l", a[0], a[1]-36, "E₀  (1, 1)", color="teal", weight=650, term="a"),
              Text("r", b[0], b[1]-36, "E₃  (9, 3)", color="amber", weight=650, term="b"),
              Circle("mix", *p, 11, stroke="paper", fill="blue", thick=3, drag=True, term="y"),
              Text("marker", p[0]+16, p[1]+32, "y", color="blue", term="y", weight=700),
              Text("track", 28, 324, "t", color="muted"), scale.axis("scale", 324, [0, .25, .5, .75, 1]),
              Line("progress", scale(0), 324, scale(t), 324, stroke="amber", thick=5, term="b"),
              Circle("position", scale(t), 324, 8, fill="blue", drag=True, term="y"))
        s.panels["extend"].add(Line("seg", 74, 94, 474, 94, stroke="muted", thick=3),
            Line("extra", 474, 94, 574, 94, stroke="rose", dash="5 5", thick=3),
            Text("start", 74, 59, "E₀"), Text("end", 474, 59, "E₃"),
            Circle("a", 74, 94, 13, fill="teal"), Circle("b", 474, 94, 13, fill="amber"),
            Circle("here", 74+400*t, 94, 9, fill="blue", drag=True, term="y"),
            Circle("outside", 574, 94, 8, fill="rose"), Text("beyond", 574, 134, "t = 1.25", color="rose"),
            Text("t", 74+400*t, 168, f"t = {t:.2f}", color="blue"))
    return lab


if __name__ == "__main__":
    print(build().save(sys.argv[1]))
