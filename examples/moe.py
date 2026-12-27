"""Synthetic top-k logits, no noise, capacity constraints or dropped tokens."""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stemviz import Animation, Arrow, COLORS, Line, Rect, Tensor, Text, Token

LOGITS = [[3, 1, 0, 2], [0, 4, 2, 1], [1, 0, 2, 3]]


def route(row, k):
    chosen = sorted(range(len(row)), key=row.__getitem__, reverse=True)[:k]
    weights = {j: math.exp(row[j]-row[chosen[0]]) for j in chosen}
    total = sum(weights.values())
    return {j: v/total for j, v in weights.items()}


def build():
    film = Animation("一个 Token 会发给几个专家？", "MoE   /   稀疏路由",
        "Shazeer et al. · https://arxiv.org/abs/1701.06538 · §2\n"
        "固定合成 logits，取每行最大的 K 个值，选中项做 softmax。省略噪声、容量限制及溢出。"
        "每个专家的输出按权重加和。图中仅展示路由和权重，未模拟专家网络。")
    for k in (2, 1):
        film.variant(f"Top-{k}")
        routes = [route(row, k) for row in LOGITS]
        selected = {(i,j) for i,row in enumerate(routes) for j in row}
        steps = [
            ("输入分数", "三行对应三个 Token，四列对应四个专家。每个分数由路由器给出。"),
            ("选择专家", f"每个 Token 只选分数最高的 {k} 个专家。高亮格展示选中的位置。"),
            ("归一化", "仅在选中项内计算 softmax，未选中项权重为零。每行的权重总和为 1。"),
            ("分发", f"3 个 Token 产生 {3*k} 次专家分配。同色标签代表同一个输入的路由副本。"),
            ("加权合并", "每个 Token 独立合并。下方展示第一个 Token 的组合，各项系数保留两位小数。"),
        ]
        for stage, (label, note) in enumerate(steps):
            f = film.step(label, note, 2400, tween=1100 if stage==3 else (450 if stage else 0))
            f.add(Text("left", 105, 37, "输入", color="muted"),
                  Text("center", 365, 37, "路由权重" if stage>=2 else "路由分数", color="muted"),
                  Text("right", 928, 37, "专家接收队列", color="muted"),
                  Line("split", 648, 74, 648, 335, dash="4 5"))
            for j in range(4):
                f.add(Text(f"e{j}", 257+73*j, 93, f"E{j}", mono=True, size=16, weight=650))
            matrix = LOGITS if stage<2 else [[f"{row[j]:.2f}" if j in row else "0" for j in range(4)] for row in routes]
            f.add(Tensor("matrix", 222, 118, matrix, cell=73, height=64,
                         selected=selected if stage else set(), color="blue"))
            for i in range(3):
                y = 148+i*64
                f.add(Token(f"token{i}", 105, y, f"T{i}", w=86, color=COLORS[i]),
                      Arrow(f"in{i}", 159, y, 207, y))
                if stage>=1:
                    for j in routes[i]:
                        f.add(Arrow(f"edge{i}.{j}", 522, y, 785, 100+68*j, color=COLORS[i], thick=2))
            for j in range(4):
                y = 100+68*j
                f.add(Rect(f"queue{j}", 796, y-28, 288, 56, r=10),
                      Text(f"expert{j}", 1048, y, f"E{j}", mono=True, weight=700))
                if stage>=3:
                    for slot,i in enumerate(i for i,row in enumerate(routes) if j in row):
                        f.add(Token(f"packet{i}.{j}", 838+71*slot, y, f"T{i}", w=62, h=36, color=COLORS[i],
                                    hint=f"T{i} → E{j} · 权重 {routes[i][j]:.4f}",
                                    start={"x":560,"y":148+64*i} if stage==3 else None, transit=True))
            if stage==4:
                terms = [f"{weight:.2f} × E{j}(T0)" for j,weight in routes[0].items()]
                f.add(Text("sum", 560, 377, "y₀  =  "+"   +   ".join(terms), size=22, mono=True, weight=650, color="blue"))
    return film


if __name__ == "__main__":
    print(build().save(sys.argv[1]))
