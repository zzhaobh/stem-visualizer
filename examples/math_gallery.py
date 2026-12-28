"""Six one-parameter experiments. Run: python3 -I examples/math_gallery.py attention out.html"""
import argparse
from html import escape
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stemviz import Circle, Line, Rect, Text, css_variables
from stemviz.mathviz import Experiment, NumberLine, Plane, barycenter, softmax


def attention():
    lab = Experiment("转动查询向量，输出会靠近谁？", "Attention  /  投影与加权",
        "Attention Is All You Need §3.2.1 · https://arxiv.org/abs/1706.03762\n"
        "单头，二维键 K₁ = (1, 0)、K₂ = (−1, 0)，查询长度固定为 2。标量值 V₁ = 5、V₂ = 1，无掩码。",
        question="拖动上半圆的蓝点。查询 Q 与两个键同时垂直时，两个值会各占多少权重？",
        control="查询与 K₁ 的夹角", height=408, initial=20,
        terms={"out": ("y", "输出值", "blue"), "a": ("p₁V₁", "V₁ 的权重", "teal"),
               "b": ("p₂V₂", "V₂ 的权重", "amber")},
        equation=["out", "=", "a", "+", "b"],
        challenge=("把 Q 的长度加倍会怎样？",
                   "夹角不变，两个点积均翻倍。分数不相等时，Softmax 会更偏向领先的一项。垂直时仍然平分。"))
    lab.detail("logits", "从水平投影到权重", "单位向量 K₁ 和 K₂ 指向相反方向。"
        "两个点积就是 Q 的水平分量与它的相反数。除以 √2 后做 Softmax，得到两个非负且和为 1 的权重。", 190)
    plane = Plane(330, 216, 85)
    values = NumberLine(110, 550, 1, 5)
    for j in range(101):
        theta = math.pi*j/100
        q = 2*math.cos(theta), 2*math.sin(theta)
        a, b = q[0]/math.sqrt(2), -q[0]/math.sqrt(2)
        w = softmax([a, b])
        y, = barycenter([(5,), (1,)], w)
        s = lab.sample(f"{1.8*j:.1f}°", dict(out=f"{y:.3f}", a=f"{w[0]:.1%}", b=f"{w[1]:.1%}"),
                       f"Q 的水平投影为 {q[0] if j!=50 else 0:+.2f}。"
                       + ("两个点积相等，输出在正中间。" if j == 50 else "水平投影指向哪一侧，哪一侧的值就占更大的权重。"))
        s.check("weighted distance", (values(y)-values(1))/440, w[0])
        s.check("log odds", math.log(w[0]/w[1]), a-b)
        x, py = plane(*q)
        s.add(plane.curve("arc", [(2*math.cos(math.pi*k/60), 2*math.sin(math.pi*k/60)) for k in range(61)], stroke="line", thick=2),
              Line("x", 65, 216, 595, 216), Line("y", 330, 24, 330, 240, dash="4 5"),
              Line("shadow", x, py, x, 216, stroke="blue", dash="4 4"),
              plane.vector("k1", (1, 0), color="teal", term="a", thick=5),
              plane.vector("k2", (-1, 0), color="amber", term="b", thick=5),
              Text("key1", 423, 243, "K₁", color="teal", term="a"),
              Text("key2", 237, 243, "K₂", color="amber", term="b"),
              plane.vector("query", q, color="blue", thick=3), Circle("Q", x, py, 11, fill="blue", drag=True),
              Text("q", x, py-23, "Q", color="blue", weight=650),
              Text("dot", 330, 280, f"Q · K₁ = {q[0]:.2f}   |   Q · K₂ = {-q[0] if j != 50 else 0:.2f}", mono=True),
              values.axis("values", 341, [1, 2, 3, 4, 5]),
              Text("v1", 550, 312, "V₁", color="teal", term="a"), Text("v2", 110, 312, "V₂", color="amber", term="b"),
              Line("w1", 110, 341, values(y), 341, stroke="teal", thick=7, term="a"),
              Line("w2", values(y), 341, 550, 341, stroke="amber", thick=7, term="b"),
              Circle("out", values(y), 341, 11, fill="blue", stroke="paper", drag=True, term="out"))
        for index, v in enumerate([a, b]):
            row = 54+80*index
            c = ("teal", "amber")[index]
            s.panels["logits"].add(Line(f"zero{index}", 335, row-20, 335, row+20, stroke="muted"),
                Line(f"bar{index}", 335, row, 335+120*v, row, stroke=c, thick=10),
                Text(f"label{index}", 76, row, ("Q · K₁", "Q · K₂")[index]+" / √2", color=c),
                Text(f"v{index}", 582, row, f"{v if j!=50 else 0:+.3f}", color=c, mono=True))
    return lab


def temperature():
    lab = Experiment("加热以后，概率向哪里移动？", "Softmax  /  概率单纯形",
        "定义 pᵢ = exp(zᵢ/T) / Σⱼ exp(zⱼ/T)。固定合成分数 z = (2, 1, 0)，T 从 0.1 到 5.1。",
        question="每个顶点代表把全部概率给一项。升高温度，蓝点会更靠近顶点还是三角形中心？",
        control="温度", initial=18, height=394,
        terms={"p": ("p₁", "第一项", "teal"), "q": ("p₂", "第二项", "amber"),
               "r": ("p₃", "第三项", "violet"), "sum": ("1", "概率总和", "blue")},
        equation=["p", "+", "q", "+", "r", "=", "sum"],
        challenge=("给三个分数都加上 100，蓝点会动吗？",
                   "不会。指数项会乘上相同的因子，约分后各项概率保持不变。"))
    vertices = [(258, 53), (81, 337), (435, 337)]
    def location(t):
        return barycenter(vertices, softmax([2, 1, 0], t))
    for i in range(101):
        t = .1+i/20
        weights = softmax([2, 1, 0], t)
        p = location(t)
        s = lab.sample(f"T = {t:.2f}", dict(zip(("p", "q", "r", "sum"), [f"{w:.2%}" for w in weights]+["100%"])),
                       "蓝点是三个顶点按概率加权的重心。温度越高，分数差异的影响越小，概率越接近均分。")
        s.check("probability mass", math.fsum(weights), 1)
        s.check("top barycentric coordinate", (337-p[1])/284, weights[0])
        for j, ((x, y), w, term, c) in enumerate(zip(vertices, weights, ("p", "q", "r"), ("teal", "amber", "violet"))):
            s.add(Line(f"edge{j}", x, y, *vertices[j-1], thick=2),
                  Circle(f"vertex{j}", x, y, 14, fill=c, term=term),
                  Text(f"name{j}", x, y+(28 if j else -29), f"分数 {2-j}", color=c, term=term),
                  Rect(f"track{j}", 490, 108+83*j, 145, 12, fill="track", stroke="none"),
                  Rect(f"prob{j}", 490, 108+83*j, w*145, 12, fill=c, stroke="none", term=term),
                  Text(f"label{j}", 490, 86+83*j, f"p{j+1}   {w:.1%}", anchor="start", color=c, term=term))
        s.add(Plane(0, 0, 1).curve("trail", [(x, -y) for x,y in (location(.1+k/20) for k in range(101))],
                                    stroke="blue", dash="4 4", opacity=.55),
              Circle("center", *barycenter(vertices, [1/3]*3), 5, fill="muted"),
              Text("mean", 278, 252, "均分", anchor="start", color="muted"),
              Circle("point", *p, 10, stroke="paper", thick=2, fill="blue", drag=True, term="sum"))
    return lab


def layernorm():
    lab = Experiment("整组平移，为什么输出不动？", "LayerNorm  /  平移不变性",
        "Layer Normalization · https://arxiv.org/abs/1607.06450\n"
        "单个样本的三个特征 (c−1, c, c+1)。总体方差，ε = 10⁻⁵，仿射参数 γ = 1，β = 0。",
        question="拖动上方的任意一个点，三个特征会一起移动。沿着均值观察，哪些距离保持不变？",
        control="共同偏移量", initial=25,
        terms={"out": ("z", "归一化后的第三项", "blue"), "d": ("x − μ", "第三项偏差", "amber"),
               "u": ("√(σ² + ε)", "分母", "teal")},
        equation=["out", "=", ("d", "u")],
        challenge=("如果只增加第三项，另外两项的输出会变吗？",
                   "会。均值和标准差会重新计算。共同平移时与均值的距离才全部保持不变。"))
    axis = NumberLine(54, 606, -4, 4)
    for i in range(101):
        c = (i-50)/20
        xs = [c-1, c, c+1]
        mu = math.fsum(xs)/3
        dev = [x-mu for x in xs]
        u = math.sqrt(math.fsum(d*d for d in dev)/3+1e-5)
        zs = [d/u for d in dev]
        s = lab.sample(f"c = {c:+.2f}", dict(d=f"{dev[2]:.2f}", u=f"{u:.4f}", out=f"{zs[2]:.4f}"),
                       "均值和三个特征走了同样远。减去均值后，三个点又落回原位，分母也保持不变。")
        s.check("center", math.fsum(zs), 0)
        s.check("invariant", zs[2], 1/math.sqrt(2/3+1e-5))
        for j, (name, row, term, color) in enumerate([("原始特征", xs, "d", "amber"), ("减去均值", dev, "d", "amber"),
                                                    ("除以标准化因子", zs, "out", "blue")]):
            y = 78+115*j
            s.add(Text(f"label{j}", 26, y-49, name, anchor="start", weight=650, color=color, term=term),
                  axis.axis(f"axis{j}", y, [-4, -2, 0, 2, 4]),
                  axis.bracket(f"gap{j}", y-23, row[1], row[2], stroke=color, thick=2, term=term))
            for k, v in enumerate(row):
                s.add(Circle(f"point{j}.{k}", axis(v), y, 9, fill=color if k else "muted", stroke="paper",
                             drag=j==0, term=term))
        s.add(Text("mean", 626, 29, f"μ = {mu:+.2f}", anchor="end", color="muted"),
              Text("scale", 626, 259, f"一格 ≈ {u:.4f}", color="teal", term="u", anchor="end"))
    return lab


def ppo():
    lab = Experiment("为什么裁剪只让一侧变平？", "PPO  /  分段目标",
        "Proximal Policy Optimization Algorithms §3 · https://arxiv.org/abs/1707.06347\n"
        "单样本最大化目标。r 是新旧策略概率比，c = clip(r, 0.8, 1.2)。分别取 A = +1 和 −1。",
        question="同一个概率比，两种优势符号。拖动竖线，观察哪一侧继续沿斜线变化，哪一侧进入平台。",
        control="概率比", initial=50, height=412,
        terms={"l": ("L", "较小者", "blue"), "r": ("rA", "原始项", "amber"), "c": ("cA", "裁剪项", "teal")},
        equation=["l", "=", "min", "(", "r", ",", "c", ")"],
        challenge=("概率比到了 1.4，负优势的目标也会停在平台上吗？",
                   "不会。当 A = −1 时，−1.4 比 −1.2 更小。目标仍然保留这次不利变化。"))
    axis = NumberLine(98, 603, .5, 1.5)
    for i in range(101):
        r = .5+i/100
        c = min(1.2, max(.8, r))
        def pair(a, b):
            return f"{a:.2f} / {b:.2f}"
        s = lab.sample(f"r = {r:.2f}", dict(l=pair(min(r,c),min(-r,-c)), r=pair(r,-r), c=pair(c,-c)),
                       "每行数字依次对应正、负优势。蓝线取两项中较小的一项。正优势在右侧变平，负优势在左侧变平。")
        s.add(Rect("region", axis(.8), 38, axis(1.2)-axis(.8), 312, fill="tealSoft", stroke="none", r=0),
              Text("interval", axis(1), 20, "裁剪区间", color="teal"),
              Line("cursor", axis(r), 38, axis(r), 355, stroke="muted", dash="3 4"),
              axis.axis("ratio", 359, [.5, .8, 1, 1.2, 1.5]))
        for j, sign in enumerate([1, -1]):
            center = 113+j*158
            def y(value):
                return center-110*(value-sign)
            value = min(sign*r, sign*c)
            s.check(f"envelope {sign}", value, min(r, 1.2) if sign>0 else -max(r, .8))
            s.add(Text(f"sign{j}", 15, center, f"A = {sign:+}", size=16, anchor="start", weight=700),
                  Line(f"raw{j}", axis(.5), y(.5*sign), axis(1.5), y(1.5*sign), stroke="amber", thick=3, term="r"))
            for k, (a,b) in enumerate([(.5,.8),(.8,1.2),(1.2,1.5)]):
                u,v = sign*max(.8,min(1.2,a)), sign*max(.8,min(1.2,b))
                s.add(Line(f"clip{j}.{k}", axis(a), y(u), axis(b), y(v), stroke="teal", thick=3, dash="4 4", term="c"),
                      Line(f"min{j}.{k}", axis(a), y(min(sign*a,u)), axis(b), y(min(sign*b,v)), stroke="blue", thick=4, term="l"))
            s.add(Circle(f"chosen{j}", axis(r), y(value), 10, fill="blue", stroke="paper", term="l", drag=True))
    return lab


def momentum():
    lab = Experiment("动量越大，越快停下来吗？", "Momentum  /  二次目标",
        "Polyak 重球法 · https://distill.pub/2017/momentum/\n"
        "f(x) = x²/2，初始 x₀ = 1、v₀ = 0，学习率 η = 0.35。vₖ₊₁ = βvₖ − ηxₖ，xₖ₊₁ = xₖ + vₖ₊₁。",
        question="从同一点出发，观察轨迹第一次穿过零点和最终停稳的区别。浅色虚线为零动量基线。",
        control="动量系数", height=452, initial=40,
        terms={"v": ("vₖ₊₁", "第 3 步速度", "blue"), "past": ("βvₖ", "继承的速度", "amber"),
               "force": ("ηxₖ", "梯度项", "teal")},
        equation=["v", "=", "past", "−", "force"],
        challenge=("某一步恰好到达最低点，下一步一定会留在那里吗？",
                   "若 βvₖ 非零，即使梯度为零，下一步也会继续移动。"))
    def run(beta):
        xs, velocities = [1.], [0.]
        for _ in range(24):
            velocities.append(beta*velocities[-1]-.35*xs[-1])
            xs.append(xs[-1]+velocities[-1])
        return xs, velocities
    plane = Plane(67, 185, 23)
    def path(key, xs, **attrs):
        return plane.curve(key, [(i, 5.6*x) for i, x in enumerate(xs)], **attrs)
    for i in range(96):
        beta = i/100
        xs, vs = run(beta)
        s = lab.sample(f"β = {beta:.2f}", dict(v=f"{vs[3]:+.3f}", past=f"{beta*vs[2]:+.3f}", force=f"{.35*xs[2]:+.3f}"),
                       f"24 步内穿过零点 {sum(a*b<0 for a,b in zip(xs,xs[1:]))} 次。"
                       "下方放大了第 3 步的两项贡献。朝左表示位置在减小。")
        s.check("velocity update", xs[3]-xs[2], beta*vs[2]-.35*xs[2])
        s.add(Text("axis", 26, 25, "位置 x", anchor="start", weight=650), Text("step", 631, 28, "迭代次数", anchor="end", color="muted"),
              NumberLine(67, 619, 0, 24).axis("track", 325, [0, 4, 8, 12, 16, 20, 24]),
              Line("zero", 67, 185, 620, 185, stroke="muted"),
              path("base", run(0)[0], stroke="muted", dash="5 5", thick=2),
              path("track.x", xs, stroke="blue", thick=3, term="v"))
        for n in [-1,0,1]:
            s.add(Text(f"level{n}", 42, plane(0,5.6*n)[1], n, size=16, color="muted"))
        for j, x in enumerate(xs):
            s.add(Circle(f"position{j}", *plane(j,5.6*x), 4, fill="blue", term="v"))
        origin, mid = 548, 548+700*beta*vs[2]
        s.add(Line("origin", origin, 366, origin, 431, dash="4 4", stroke="muted"),
              Text("step3", 22, 397, "第 3 步", weight=650, anchor="start"),
              Line("connector", mid, 380, mid, 418, dash="4 4", stroke="muted"))
        for j, (color, left, right, name) in enumerate([("amber", origin, mid, "past"),
                                                       ("teal", mid, origin+700*vs[3], "force")]):
            y = 380+j*38
            s.add(Line(f"part{j}", left, y, right, y, stroke=color, thick=4, term=name,
                       arrow=abs(right-left)>12, opacity=int(left!=right)),
                  Circle(f"tip{j}", right, y, 4, fill=color, term=name))
    return lab


def muon():
    lab = Experiment("长短轴差得很远，正交化后呢？", "Muon  /  奇异值与形状",
        "Muon · Keller Jordan · https://kellerjordan.github.io/posts/muon/\n"
        "满秩二维对角矩阵 G = diag(s, 0.75)，s ≥ 1。仅展示理想极分解的正交因子。"
        "实际有限步 Newton–Schulz 是近似，还可能包含额外缩放。这里没有模拟完整优化器。",
        question="拖动左边椭圆的右端。右边显示把两个非零奇异值都替换为 1 后，同一组方向的像。",
        control="第一奇异值", initial=55, height=352,
        terms={"q": ("Q", "输出轴长比", "blue"), "g": ("G", "输入轴长比", "teal"),
               "scale": ("(GᵀG)⁻¹ᐟ²", "两轴缩放倍数", "amber")},
        equation=["q", "=", "g", "·", "scale"],
        challenge=("如果输入已经是单位矩阵，理想正交化还会改变单位圆吗？",
                   "不会。它的两个奇异值已经都是 1。这个结论描述理想的正交因子，不能据此断言有限步迭代完全等于它。"))
    for i in range(101):
        a = 1+i/50
        s = lab.sample(f"s = {a:.2f}", dict(q="1.00", g=f"{a/.75:.2f}", scale=f"{1/a:.2f}, {1/.75:.2f}"),
                       f"原图的长短轴比为 {a/.75:.2f}。两条主轴的方向固定，理想正交化消除了伸缩差异。")
        normalized = tuple(v/math.sqrt(v*v) for v in (a, .75))
        s.check("equal radii", normalized[0]/normalized[1], 1)
        s.add(Line("split", 330, 20, 330, 324))
        for j,(sx,sy) in enumerate([(a,.75), normalized]):
            plane = Plane(166+328*j, 178, 46)
            term, color = ("q", "blue") if j else ("g", "teal")
            s.add(Text(f"title{j}", plane.x, 36, ("G 作用于单位圆","Q 作用于单位圆")[j], weight=680),
                  Circle(f"ref{j}", plane.x, plane.y, 46, fill="none", stroke="muted", dash="4 4"),
                  plane.ellipse(f"oval{j}", (sx,sy), stroke=color, thick=3, term=term),
                  plane.vector(f"first{j}", (sx,0), color="amber", term="scale", thick=3),
                  plane.vector(f"second{j}", (0,sy), color="amber", term="scale", thick=3),
                  Circle(f"major{j}", *plane(sx, 0), 9, fill=color, term=term, drag=j==0),
                  Text(f"axes{j}", plane.x, 297, f"半轴  {sx:.2f}  ×  {sy:.2f}", mono=True))
    return lab


TOPICS = {"attention": attention, "softmax": temperature, "layernorm": layernorm,
          "ppo": ppo, "momentum": momentum, "muon": muon}


def gallery(directory):
    """Export an independent set of experiments and a static offline index."""
    from examples import grpo_ruler, moe_balance
    directory.mkdir()
    entries = {"grpo": grpo_ruler.build, "moe": moe_balance.build, **TOPICS}
    links = []
    for i, (name, build) in enumerate(entries.items(), 1):
        lab = build()
        lab.save(directory / (name+".html"))
        links.append(f'<a href="{name}.html"><small>{i:02}　{escape(lab.data["topic"])}</small>'
                     f'<strong>{escape(lab.data["title"])}</strong><span>{escape(lab.lab["control"])}　→</span></a>')
    page = """<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>数学直觉实验室 · STEM Visualizer</title>
<style>
:root{color-scheme:light;""" + css_variables() + """}
body{font:16px/1.55 system-ui,sans-serif;color:var(--ink);margin:auto;max-width:1024px;padding:4vw;background:var(--page)}
header{font:700 14px ui-monospace,monospace;color:var(--teal);letter-spacing:.11em}h1{margin:12px 0 4px}
p{color:var(--muted);margin:0 0 26px}main{display:grid;grid-template-columns:1fr 1fr;gap:14px}
a{display:grid;gap:10px;align-content:space-between;border:1px solid var(--line);padding:20px 24px;border-radius:14px;background:var(--paper);color:inherit;text-decoration:none}
a:hover,a:focus-visible{border-color:var(--blue);box-shadow:0 5px 16px var(--blueSoft)}
small{font-weight:650;color:var(--teal)}strong{font-size:20px}span{font-size:14px;color:var(--blue)}
@media(max-width:720px){main{grid-template-columns:1fr}a{padding:16px}}
</style><header>STEM VISUALIZER</header><h1>数学直觉实验室</h1>
<p>先预测变化方向，再拖动图形或滑块。点击公式，看看每一项对应图中的哪一部分。</p>
<main>""" + "\n".join(links) + "</main></html>"
    index = directory / "index.html"
    index.write_text(page, encoding="utf-8")
    return index.resolve()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic", choices=[*TOPICS, "all"])
    parser.add_argument("output", type=Path, help="A new file, or a new directory for all")
    args = parser.parse_args()
    print(gallery(args.output) if args.topic == "all" else TOPICS[args.topic]().save(args.output))
