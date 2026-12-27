"""Hold r3 and the group mean fixed. Run with a fresh output path."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from examples.grpo import advantages
from stemviz import Circle, Line, PathShape, Text
from stemviz.mathviz import Experiment, NumberLine, Plane, square


def build():
    lab = Experiment("分数没变，为什么优势变了？", "GRPO  /  组内标准化",
        "DeepSeekMath §4.1.2 · https://arxiv.org/abs/2402.03300\n"
        "仅展示结果监督下的组内标准化。四条合成回答，采用总体标准差，分母加 ε = 10⁻⁶。显示值经过四舍五入。",
        question="回答 3 始终得 0.5 分，组均值固定在 0.625。拉开前两个分数，回答 3 的优势会离零更近，还是更远？",
        control="拉开回答 1 和 2 的分数",
        terms={"delta": ("r₃ − μ", "离均值的有向距离", "amber"),
               "unit": ("σ + ε", "一格有多长", "teal"),
               "adv": ("A₃", "回答 3 的优势", "blue")},
        equation=["adv", "=", ("delta", "unit")], height=416,
        challenge=("换个问题。四条奖励都加上 2，优势会变吗？",
                   "均值也增加 2，偏差和标准差都不变，所以每条优势都不变。若全组同分，分子和标准差都为零，ε 使结果为零。"))
    lab.detail("area", "为什么一格会变长？把偏差铺成正方形",
        "每个正方形的边长是 |rᵢ − μ|。把四块面积取平均，得到右边正方形的面积 σ²。"
        "开方得到它的边长 σ，又回到了奖励的单位。尺子还加上了极小的 ε。", 212)
    lab.detail("proof", "两个分数一加一减，怎样用勾股定理看出方差在增大？",
        "四条奖励依次是 ½ + d、½ − d、½、1。把前两项偏差作为横纵坐标，得到 P。\n"
        "同分时 P 在 M = (−⅛, −⅛)。随着分差增加，P 沿 (1, −1) 移动，方向与 OM 垂直。"
        "所以 M 是这条直线上离原点最近的点。\n"
        "OP² = OM² + MP² = 1/32 + 2d²。加上后两项不变的偏差平方，再除以 4，得到 σ² = 3/64 + d²/2。", 402)
    x = NumberLine(120, 548, 0, 1)
    mean_x = x(5/8)
    z = NumberLine(mean_x-222, mean_x+222, -1, 1)
    plane = Plane(224, 65, 414)
    for step in range(101):
        d = step/200
        rewards = [.5+d, .5-d, .5, 1]
        mu, sigma, values = advantages(rewards)
        delta, unit, a = rewards[2]-mu, sigma+1e-6, values[2]
        state = lab.sample(f"分差  {2*d:.2f}",
            dict(delta=f"{delta:+.3f}", unit=f"{unit:.3f}", adv=f"{a:+.3f}"),
            f"回答 3 在均值左侧 {abs(a):.3f} 格。" + ("橙色距离没变。绿色的一格越长，同一段距离所占的格数越少。"
                if step else "先记住蓝点的位置，再向右拖动滑块或回答 1 的圆点。"))
        state.check("fixed mean", mu, 5/8)
        state.check("variance from perpendicular displacement", sigma**2, 3/64+d*d/2)
        state.check("measured in units", (z(a)-z(0))/(z(1)-z(0)), (x(.5)-mean_x)/(x(mu+unit)-mean_x))
        state.add(Text("raw", 22, 25, "01   奖励轴", weight=700, anchor="start"),
                  Text("mean", mean_x, 25, f"均值  μ = {mu:.3f}", weight=650),
                  Line("center", mean_x, 45, mean_x, 235, stroke="muted", dash="4 4"),
                  x.axis("reward", 217, [0, .25, .5, .75, 1]))
        for i, r in enumerate(rewards):
            key, y = f"r{i+1}", 65+i*42
            c = "amber" if i == 2 else "muted"
            link = {"term": "delta"} if i == 2 else {}
            state.add(Text(key+".label", 22, y, f"回答 {i+1}", color=c, anchor="start"),
                      Line(key+".base", x(0), y, x(1), y),
                      Line(key+".gap", mean_x, y, x(r), y, stroke=c, thick=5 if i == 2 else 2, **link),
                      Circle(key, x(r), y, 9 if i < 3 else 6, fill=c, stroke="paper", drag=i<2, **link),
                      Text(key+".score", 638, y, f"{r:.3f}", anchor="end", mono=True, color=c))
        state.add(Text("offset", x(.5)-18, 149, f"{delta:+.3f}", color="amber", anchor="end", term="delta"),
                  x.bracket("ruler", 270, mu, mu+unit, stroke="teal", thick=2.5, term="unit"),
                  Text("unit", mean_x-16, 270, "一格  σ + ε", color="teal", anchor="end", term="unit"),
                  Text("size", x(mu+unit)+12, 270, f"{unit:.3f}", color="teal", anchor="start", term="unit"),
                  Line("split", 22, 297, 638, 297),
                  Text("norm", 22, 322, "02   优势轴", weight=700, anchor="start"),
                  z.axis("z", 365, [-1, -.5, 0, .5, 1]),
                  z.bracket("standard", 333, 0, 1, stroke="teal", thick=2.5, term="unit"),
                  Text("one", z(.5), 318, "一格", color="teal", term="unit", size=16),
                  Line("distance", z(0), 365, z(a), 365, stroke="blue", thick=5, term="adv"),
                  Circle("answer", z(a), 365, 10, fill="blue", stroke="paper", term="adv", drag=True),
                  Text("value", z(a), 334, f"{a:+.3f}", mono=True, color="blue", term="adv"))
        area = state.panels["area"]
        for i, v in enumerate([r-mu for r in rewards]+[sigma]):
            center = 578 if i == 4 else 66+i*104
            c = "teal" if i == 4 else "amber" if i == 2 else "muted"
            area.add(square(f"sq{i}", center, 136, v, 150,
                            fill=c+"Soft" if c != "muted" else "track", stroke=c),
                     Text(f"name{i}", center, 164, "平均面积 σ²" if i == 4 else f"回答 {i+1}", color=c))
        area.add(Text("average", 463, 98, "平均 →"), Text("variance", 330, 29, f"σ² ≈ {sigma**2:.6f}   ·   σ ≈ {sigma:.4f}"))
        proof = state.panels["proof"]
        o, m, p = plane(0, 0), plane(-.125, -.125), plane(d-.125, -d-.125)
        proof.add(Line("axis1", 60, 65, 536, 65), Line("axis2", 224, 26, 224, 370),
                  Text("x", 521, 42, "r₁ − μ"), Text("y", 160, 28, "r₂ − μ"),
                  Line("locus", *plane(-.29, .04), *plane(.405, -.655), stroke="muted", dash="4 5"),
                  Line("om", *o, *m, stroke="amber", thick=4), Line("mp", *m, *p, stroke="blue", thick=4),
                  Line("op", *o, *p, stroke="teal", thick=4),
                  PathShape("right", "M9 -9l9 9 -9 9", x=m[0], y=m[1], opacity=int(d>.04)),
                  Circle("P", *p, 9, fill="teal", drag=True), Text("point", p[0]-15, p[1]+16, "P", color="teal"),
                  Text("foot", m[0]-40, m[1], "M", color="amber"), Text("origin", o[0]+17, o[1]-18, "O"),
                  Text("d", 580, 190, f"d = {d:.3f}", mono=True),
                  Text("sum", 330, 377, "OP²  =  OM²  +  MP²", weight=650))
    return lab


if __name__ == "__main__":
    print(build().save(sys.argv[1]))
