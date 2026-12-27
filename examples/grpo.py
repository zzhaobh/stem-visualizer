"""Group-relative outcome rewards. Run: python3 examples/grpo.py grpo.html"""
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stemviz import Animation, Arrow, Line, Rect, Text, Token


def advantages(rewards):
    mean = statistics.mean(rewards)
    std = statistics.pstdev(rewards)
    return mean, std, [(r-mean)/(std+1e-6) for r in rewards]


def build():
    film = Animation("同一个奖励，为什么优势会变？", "GRPO   /   组内归一化",
        "DeepSeekMath §4.1.2 · https://arxiv.org/abs/2402.03300\n"
        "结果监督示意。每组 4 条合成回答。这里采用总体标准差并在分母加 1e−6。"
        "仅展示组内优势计算，未展示策略比率、裁剪或 KL 项。")
    for name, rewards in [("混合奖励", [1, 0, .5, 1]), ("高分组", [1, 1, .5, 1]), ("全部同分", [.5]*4)]:
        film.variant(name)
        mean, std, values = advantages(rewards)
        steps = [
            ("采样", "同一道题生成四条回答。每条回答只与这一组里的其他回答比较。"),
            ("打分", f"逐条给出结果奖励。四个奖励的平均值 μ = {mean:.3f}。"),
            ("减去均值", "先看偏差 r − μ。色条从零线出发，左边低于均值，右边高于均值。"),
            ("标准化", f"总体标准差 σ = {std:.3f}。"+("所有奖励相同，分子为 0，优势全为 0。" if not std else
                f"回答 3 的奖励固定为 0.50，当前优势为 {values[2]:+.3f}。切换分组观察变化。")),
            ("分配优势", "结果监督下，同一回答的各个有效生成 token 共享这条回答的优势。方块只示意生成位置。"),
        ]
        for stage, (label, note) in enumerate(steps):
            frame = film.step(label, note, 2500)
            frame.add(Text("q", 36, 36, "同一问题", anchor="start", color="muted"),
                      Text("samples", 254, 36, "回答", color="muted"),
                      Text("reward", 400, 36, "奖励 r", color="muted"),
                      Text("scale", 680, 36, "A = (r − μ) / (σ + 10⁻⁶)" if stage>=3 else "偏差  r − μ", weight=650),
                      Text("result", 987, 36, "优势 A", color="muted"),
                      Line("rule", 36, 68, 1084, 68),
                      Rect("prompt", 36, 196, 100, 58, stroke="blue", fill="blueSoft"),
                      Text("promptText", 86, 225, "Q", color="blue", size=24, weight=700))
            if stage>=2:
                frame.add(Line("zero", 680, 82, 680, 363, stroke="muted", dash="4 4"))
                for j, val in enumerate((-2,0,2)):
                    frame.add(Text(f"tick{j}", 680+val*90, 385, val, mono=True, size=15, color="muted"))
            for i, (reward, value) in enumerate(zip(rewards, values)):
                y = 114 + i*74
                tag = str(i)
                amount = value if stage>=3 else reward-mean
                color = "teal" if amount>0 else "amber" if amount<0 else "blue"
                frame.add(Arrow("branch"+tag, 136, 225, 192, y, color="line"),
                          Token("a"+tag, 254, y, f"回答 {i+1}", w=108))
                if stage>=1:
                    frame.add(Text("r"+tag, 400, y, f"{reward:.2f}", size=21, weight=650, mono=True))
                if stage>=2:
                    delta = 90*amount
                    frame.add(Rect("bar"+tag, 680+min(0, delta), y-10, abs(delta), 20, r=4, fill=color,
                                   stroke="none", **({"start": {"x":680,"w":0}} if stage==2 else {})))
                if stage>=3:
                    frame.add(Text("v"+tag, 987, y-10 if stage==4 else y, f"{value:+.3f}", size=21,
                                   weight=700, mono=True, color=color))
                if stage==4:
                    count = [5, 3, 6, 4][i]
                    for j in range(count):
                        frame.add(Rect(f"t{i}-{j}", 987-count*9+18*j, y+10, 14, 10,
                                       r=2, fill=color, stroke="none", start={"w":0}))
    return film


if __name__ == "__main__":
    print(build().save(sys.argv[1]))
