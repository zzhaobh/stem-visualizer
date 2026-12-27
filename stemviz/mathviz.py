"""Controlled, discrete math experiments. Only data goes into the offline player."""
from __future__ import annotations

import math
from dataclasses import dataclass

from . import Arrow, Frame, Line, PathShape, Rect, Text, _Figure, _shape


@dataclass(frozen=True)
class NumberLine:
    """Map data to a horizontal screen interval without clipping out-of-domain values."""
    left: float
    right: float
    low: float
    high: float

    def __post_init__(self):
        if not (self.high > self.low and self.right > self.left and
                all(map(math.isfinite, (self.low, self.high, self.left, self.right)))):
            raise ValueError("Use finite, increasing scale and screen intervals")

    def __call__(self, v):
        return self.left + (v-self.low) * (self.right-self.left) / (self.high-self.low)

    def axis(self, key, y, ticks):
        yield Line(key, self.left, y, self.right, y, thick=2)
        for i, v in enumerate(ticks):
            x = self(v)
            yield Line(f"{key}.tick{i}", x, y-6, x, y+6, stroke="muted")
            yield Text(f"{key}.label{i}", x, y+23, f"{v:g}", size=16, color="muted")

    def bracket(self, key, y, start, end, **attrs):
        a, b = self(start), self(end)
        yield Line(key, a, y, b, y, **attrs)
        for i, x in enumerate((a, b)):
            yield Line(f"{key}.{i}", x, y-6, x, y+6, **attrs)


@dataclass(frozen=True)
class Plane:
    """Isotropic coordinates, with the mathematical y axis pointing up."""
    x: float
    y: float
    scale: float

    def __post_init__(self):
        if self.scale <= 0 or not all(map(math.isfinite, (self.x, self.y, self.scale))):
            raise ValueError("A plane needs a finite origin and positive scale")

    def __call__(self, x, y):
        return self.x+self.scale*x, self.y-self.scale*y

    def vector(self, key, tip, start=(0, 0), **attrs):
        return Arrow(key, *self(*start), *self(*tip), **attrs)

    def ellipse(self, key, radii, center=(0, 0), **attrs):
        rx, ry = radii
        if not all(math.isfinite(r) and r > 0 for r in radii):
            raise ValueError("Use two positive finite radii")
        return _shape("ellipse", key, *self(*center), rx=rx*self.scale, ry=ry*self.scale, **attrs)

    def curve(self, key, points, **attrs):
        coords = [self(*p) for p in points]
        if len(coords) < 2 or not all(math.isfinite(v) for p in coords for v in p):
            raise ValueError("A curve needs at least two finite points")
        return PathShape(key, "M"+" L".join(f"{x:.4f} {y:.4f}" for x, y in coords), **attrs)


def square(key, center, baseline, offset, scale, **attrs):
    """A squared magnitude represented as area, sharing a length scale."""
    if not math.isfinite(scale) or scale <= 0:
        raise ValueError("Use a positive length scale")
    side = abs(offset)*scale
    return Rect(key, center-side/2, baseline-side, side, side, r=0, **attrs)


def softmax(logits, temperature=1):
    if not logits or not all(map(math.isfinite, logits)) or not math.isfinite(temperature) or temperature <= 0:
        raise ValueError("Softmax needs finite logits and positive temperature")
    peak = max(logits)
    values = [math.exp((x-peak)/temperature) for x in logits]
    total = math.fsum(values)
    return [v/total for v in values]


def barycenter(points, weights):
    """Convex combination, also usable for probability simplex coordinates."""
    if (not points or not points[0] or len(points) != len(weights)
            or any(len(p) != len(points[0]) or not all(map(math.isfinite, p)) for p in points)
            or any(w < 0 or not math.isfinite(w) for w in weights)
            or not math.isclose(math.fsum(weights), 1, abs_tol=1e-10)):
        raise ValueError("Use finite matching points and nonnegative weights summing to one")
    return tuple(math.fsum(x*w for x, w in zip(column, weights)) for column in zip(*points))


class Sample(Frame):
    """A complete state. Keep auxiliary proof diagrams synchronized with the main view."""

    def __init__(self, label, readings, note, panels):
        super().__init__(label, note, 1, 0)
        self.readings = readings
        self.panels = {name: Frame(name, "", 1, 0) for name in panels}
        self.invariants = {}

    def check(self, name, actual, expected, *, tolerance=1e-9):
        if not (math.isfinite(tolerance) and tolerance >= 0 and math.isfinite(actual) and math.isfinite(expected) and
                math.isclose(actual, expected, abs_tol=tolerance, rel_tol=tolerance)):
            raise ValueError(f"{self.data['label']} · {name}: expected {expected}, got {actual}")
        if name in self.invariants:
            raise ValueError(f"Duplicate check {name}")
        self.invariants[name] = (actual, expected, tolerance)


def _columns(frames, terms):
    # Store the drawing once and only include columns for attributes that vary.
    rows = [frame.data["items"] for frame in frames]
    if not rows[0]:
        raise ValueError("Each view needs a drawing")
    keys = [(s["id"], s["type"]) for s in rows[0]]
    if any([(s["id"], s["type"]) for s in row] != keys for row in rows[1:]):
        raise ValueError("Keep IDs, types and paint order stable across samples")
    for shapes in zip(*rows):
        base = shapes[0]
        for shape in shapes:
            if shape.keys() != base.keys():
                raise ValueError(f"Keep attributes stable for {base['id']}")
            if "term" in shape and shape["term"] not in terms:
                raise ValueError(f"Unknown formula term on {base['id']}")
        changes = {key: [s[key] for s in shapes] for key in base
                   if any(s[key] != base[key] for s in shapes[1:])}
        yield dict(base=base, changes=changes)


class Experiment(_Figure):
    """One controlled parameter. Formula terms map IDs to (symbol, description, color)."""

    def __init__(self, title, topic, source, *, question, control, terms, equation,
                 challenge, initial=0, height=380, theme="light", badge="合成示例"):
        super().__init__(title, topic, source, theme=theme, badge=badge)
        if not question or not control or len(challenge) != 2 or not all(challenge):
            raise ValueError("Supply a prediction, control and transfer question with answer")
        if not terms or any(len(spec) != 3 for spec in terms.values()):
            raise ValueError("Each term needs a symbol, description and color")
        used = set()
        for token in equation:
            if isinstance(token, tuple):
                if len(token) != 2 or not set(token) <= terms.keys():
                    raise ValueError("A fraction needs two term IDs")
                used.update(token)
            elif token in terms:
                used.add(token)
            elif token not in ("=", "+", "−", "×", "·", "(", ")", "÷", "≈", "min", ","):
                raise ValueError(f"Unknown term or operator {token}")
        if used != terms.keys():
            raise ValueError("Show each term in the equation")
        self.lab = dict(question=question, control=control, terms=terms, equation=equation,
                        challenge=challenge, initial=initial, height=height)
        self.panels = {}
        self.samples = []

    def detail(self, key, title, explanation, height):
        if self.samples or key in self.panels:
            raise ValueError("Declare each detail once, before sampling")
        self.panels[key] = dict(title=title, explanation=explanation, height=height)

    def sample(self, label, readings, note):
        if readings.keys() != self.lab["terms"].keys():
            raise ValueError("Supply one reading per formula term")
        state = Sample(str(label), dict(readings), str(note), self.panels)
        self.samples.append(state)
        return state

    def html(self):
        if (len(self.samples) < 2 or type(self.lab["initial"]) is not int
                or not 0 <= self.lab["initial"] < len(self.samples)):
            raise ValueError("Provide two or more samples and a valid initial index")
        terms = self.lab["terms"]
        panels = [dict(**spec, shapes=list(_columns([s.panels[key] for s in self.samples], terms)))
                  for key, spec in self.panels.items()]
        samples = [dict(label=s.data["label"], note=s.data["note"], readings=s.readings,
                        checks=s.invariants) for s in self.samples]
        lab = dict(self.lab, samples=samples, shapes=list(_columns(self.samples, terms)), panels=panels)
        return self._document(dict(self.data, experiment=lab))
