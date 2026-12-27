"""Single-module FSDP with reshard_after_forward=True."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stemviz import Animation, COLORS, GPU, Memory, Rect, Text


def build():
    film = Animation("参数分片，计算时如何还原？", "FSDP   /   全分片数据并行",
        "PyTorch fully_shard · reshard_after_forward=True\n"
        "https://github.com/pytorch/pytorch/blob/main/torch/distributed/fsdp/_fully_shard/_fully_shard.py\n"
        "一个模块，均分到 N 个 rank。示意梯度 g[r,j] = 2r + j，按 rank 求平均。"
        "只统计逻辑参数块，不估算实际峰值显存、临时缓冲、优化器状态或传输耗时。")
    for n in (4, 2):
        film.variant(f"{n} GPUs")
        centers = [560 + (i-(n-1)/2)*(266 if n==4 else 422) for i in range(n)]
        steps = [
            ("分片常驻", f"每张卡只持有本模块权重的 1/{n}。颜色和编号指向分片的归属。"),
            ("前向聚合", "All-gather 将其他卡的分片复制过来。每张卡用完整权重计算不同批次。"),
            ("释放副本", "本例开启前向后重新分片。释放完整权重，保留各自负责的分片。"),
            ("反向聚合", "反向计算前再次 all-gather，恢复完整权重，计算本地梯度。"),
            ("本地梯度", "本例用 g[r,j] = 2r + j 表示第 r 张卡对第 j 块的梯度。按列观察各卡对同一块的贡献。"),
            ("归约分片", f"Reduce-scatter 按块聚合梯度并按卡数取平均。第 j 张卡得到第 j 块的平均梯度 {n-1} + j。"),
        ]
        for k, (label, note) in enumerate(steps):
            f = film.step(label, note, 2400, tween=900 if k in (1,3,5) else 0)
            full = k in (1,3)
            f.add(Text("module", 560, 35, "本模块 · 权重 W 按行均分" if k<4 else "本模块 · 梯度 g 按权重分片对齐", size=22, weight=680),
                  Text("footer", 560, 386, "每卡可用的权重块数   ·   不含梯度、优化器与临时缓冲", color="muted", size=16))
            for i, cx in enumerate(centers):
                color = COLORS[i]
                f.add(GPU(f"gpu{i}", cx-116, 98, f"GPU {i}", w=232, h=250, color=color))
                for j in range(n):
                    x = cx+(j-(n-1)/2)*49
                    f.add(Rect(f"slot{i}.{j}", x-22, 169, 44, 46, fill="bg", r=6, dash="3 3"))
                    if full or i==j:
                        f.add(Rect(f"w{i}.{j}", x-22, 169, 44, 46, r=6, fill=COLORS[j]+"Soft", stroke=COLORS[j]),
                              Text(f"label{i}.{j}", x, 192, f"W{j}", color=COLORS[j], weight=700, mono=True, size=17))
                    if k in (1,3,5) and i!=j:
                        # A transient copy travels on a separate lane above the GPUs.
                        src, dst = (cx, centers[j]) if k == 5 else (centers[j], cx)
                        f.add(Rect(f"copy{k}.{i}.{j}", dst-10, 64+j*6, 20, 5, r=2, fill=COLORS[j], stroke="none",
                                   start={"x": src-10,"opacity":1}, opacity=0))
                    if k==4 or (k==5 and i==j):
                        g = 2*i+j if k==4 else n-1+j
                        f.add(Text(f"grad{i}.{j}", x, 250, g, color=COLORS[j], weight=700, mono=True, size=20))
                if k<4:
                    f.add(Text(f"state{i}", cx, 250, "完整权重" if full else "常驻分片", color="muted"))
                used = n if full else 1
                f.add(Memory(f"mem{i}", cx-92, 304, used, n, w=122, h=10, color=color),
                      Text(f"memValue{i}", cx+68, 309, f"{used}/{n}", mono=True, size=17))
    return film


if __name__ == "__main__":
    print(build().save(sys.argv[1]))
