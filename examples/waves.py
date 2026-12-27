"""Compare two spatial snapshots at fixed wave speed. Run with a fresh HTML path."""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stemviz import Circle, Line, Rect, Text
from stemviz.mathviz import Experiment, NumberLine, Plane


def build():
    speed, reference = 4, 1
    lab = Experiment("What happens when frequency doubles?", "Physics  /  Wavelength",
        "A sinusoidal wave travels one wavelength per period, so v = λf. "
        "Both snapshots use the same amplitude and speed, with a crest aligned at x = 1 m.",
        question="At 4 m/s, how many cycles fit in 8 m? Drag the gold dot toward the first crest.",
        control="Frequency", height=408, badge="Ideal wave",
        terms={"length": ("λ", "Wavelength", "amber"), "speed": ("v", "Wave speed", "teal"),
               "frequency": ("f", "Frequency", "blue")},
        equation=["length", "=", ("speed", "frequency")],
        challenge=("What if speed and frequency both double?",
                   "The wavelength stays the same. Each cycle lasts half as long, "
                   "but the wave travels twice as fast."))
    x = NumberLine(38, 622, 0, 8)
    for step in range(101):
        frequency = 1 + step / 100
        length = speed / frequency
        s = lab.sample(f"{frequency:.2f} Hz",
            dict(length=f"{length:.2f} m", speed=f"{speed} m/s", frequency=f"{frequency:.2f} Hz"),
            f"The shaded span covers one cycle. The full 8 m now holds {8 / length:.2f} cycles.")
        s.check("crest spacing on the distance axis", (x(1 + length) - x(1)) / (x(8) - x(0)),
                speed / (8 * frequency))
        s.check("wave cycles in 8 m", 8 / length, 2 * frequency)
        for i in range(9):
            s.add(Line(f"grid{i}", x(i), 77, x(i), 355, dash="3 6"))
        s.add(Line("distance", x(0), 358, x(8), 358, thick=2),
              Text("speed", x(8), 183, f"v = {speed} m/s", anchor="end", term="speed", color="teal"))
        for i in range(0, 9, 2):
            s.add(Line(f"tick{i}", x(i), 352, x(i), 364, stroke="muted"),
                  Text(f"metres{i}", x(i), 381, f"{i} m", color="muted"))
        for key, y, wavelength, color in [("ref", 121, speed / reference, "muted"), ("wave", 293, length, "blue")]:
            active = key == "wave"
            mark = "amber" if active else "muted"
            span = {"term": "length"} if active else {}
            curve = {"term": "frequency"} if active else {}
            left, right = x(1), x(1 + wavelength)
            # Hold the first crest still so the moving second crest measures λ directly.
            plane = Plane(x(0), y, x(1) - x(0))
            amplitude = .56
            crest = plane(1, amplitude)[1]
            points = [(i / 20, amplitude * math.cos(math.tau * (i / 20 - 1) / wavelength))
                      for i in range(161)]
            s.add(Rect(key+".band", left, y-50, right-left, 100, r=0, stroke="none",
                       fill="amberSoft" if active else "track", opacity=.7, **span),
                  Line(key+".axis", x(0), y, x(8), y, stroke="muted", opacity=.55),
                  plane.curve(key, points, stroke=color, thick=3.5, **curve),
                  x.bracket(key+".span", y-64, 1, 1+wavelength, stroke=mark, thick=2.5, **span),
                  Text(key+".length", (left+right)/2, y-87, f"λ = {wavelength:.2f} m",
                       color=mark, weight=650, size=21, **span),
                  Text(key+".label", x(8), y-75, f"f = {frequency:.2f} Hz" if active else f"Reference · {reference} Hz",
                       color=color, weight=650, size=21, anchor="end", **curve),
                  Circle(key+".start", left, crest, 6, fill=mark, stroke="paper", **span),
                  Circle(key+".end", right, crest, 10 if active else 6, fill=mark,
                         stroke="paper", thick=2, drag=active, **span))
    return lab


if __name__ == "__main__":
    print(build().save(sys.argv[1]))
