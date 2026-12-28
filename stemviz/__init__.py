"""Author offline, seekable SVG animations with the Python standard library."""
from __future__ import annotations

import json
from pathlib import Path

WIDTH, HEIGHT = 1120, 416
COLORS = ("blue", "teal", "amber", "violet", "rose", "cyan")
_TEMPLATE = Path(__file__).with_name("player.html")
_MARKER = '<script type="application/json" id="film"></script>'
_PALETTES = json.loads(_TEMPLATE.with_name("palette.json").read_text(encoding="utf-8"))


def palette(theme="light"):
    """Return a copy of the shared colors for custom artwork, including static SVG."""
    return _PALETTES[theme].copy()


def css_variables(theme="light"):
    """Inline trusted colors in the same order as the Node renderer and verifier."""
    return "".join(f"--{key}:{color};" for key, color in _PALETTES[theme].items())


def _shape(kind, key, x, y, **attrs):
    return {"type": kind, "id": key, "x": x, "y": y, **attrs}


def Text(key, x, y, text, *, size=18, color="ink", weight=500,
         anchor="middle", mono=False, limit=None, **attrs):
    """Text centered at (x, y). Use a width limit for labels inside a container."""
    return _shape("text", key, x, y, text=str(text), size=size, fill=color, weight=weight,
                  anchor=anchor, mono=mono, limit=limit, **attrs)


def Rect(key, x, y, w, h, *, fill="paper", stroke="line", r=10, **attrs):
    return _shape("rect", key, x, y, w=w, h=h, fill=fill, stroke=stroke, r=r, **attrs)


def Circle(key, x, y, r, *, fill="blue", **attrs):
    return _shape("circle", key, x, y, r=r, fill=fill, **attrs)


def PathShape(key, d, *, x=0, y=0, stroke="muted", fill="none", **attrs):
    """An arbitrary SVG path, translated by (x, y)."""
    return _shape("path", key, x, y, d=d, stroke=stroke, fill=fill, **attrs)


def Line(key, x, y, x2, y2, *, stroke="line", **attrs):
    return _shape("line", key, x, y, x2=x2, y2=y2, stroke=stroke, **attrs)


def Arrow(key, x, y, x2, y2, *, color="muted", thick=2, **attrs):
    return Line(key, x, y, x2, y2, stroke=color, thick=thick, arrow=True, **attrs)


def Token(key, x, y, label, *, color="blue", w=98, h=40, **attrs):
    """A labeled payload with a stable ID. x/y refer to its center."""
    return _shape("token", key, x, y, w=w, h=h, color=color, text=str(label), **attrs)


def Tensor(key, x, y, values, *, cell=46, height=38, color="blue", selected=None):
    """A rectangular matrix. Optional selected is a set of (row, column) cells."""
    if not values or not values[0] or any(len(row) != len(values[0]) for row in values):
        raise ValueError("Tensor needs a non-empty rectangular matrix")
    for i, row in enumerate(values):
        for j, value in enumerate(row):
            tag = f"{key}.{i}.{j}"
            cx, cy = x + j * cell, y + i * height
            active = selected is None or (i, j) in selected
            yield Rect(tag, cx, cy, cell-4, height-4, r=5,
                       fill=color+"Soft" if active else "paper",
                       stroke=color if active else "line")
            if value is not None:
                yield Text(tag+".value", cx+(cell-4)/2, cy+(height-4)/2, value,
                           color=color if active else "muted", size=16, weight=650,
                           mono=True, limit=cell-8)


def GPU(key, x, y, label, *, color="blue", w=180, h=150):
    """A stationary GPU enclosure with pins, chip icon and an open body."""
    for j in range(6):
        for side, px in enumerate([x-6, x+w]):
            yield Rect(f"{key}.pin{side}.{j}", px, y+h/2-32+j*12, 6, 5,
                       fill="line", stroke="none", r=1)
    yield Rect(key, x, y, w, h, r=16, stroke="line", thick=1.5)
    yield Rect(key+".chip", x+17, y+14, 18, 18, fill=color+"Soft", stroke=color, r=4)
    yield Rect(key+".core", x+22, y+19, 8, 8, fill=color, stroke="none", r=2)
    yield Text(key+".title", x+46, y+23, label, color=color, anchor="start",
               size=17, weight=700, mono=True, limit=w-56)
    yield Line(key+".rule", x, y+46, x+w, y+46)


def Memory(key, x, y, used, capacity, *, w=144, h=12, color="teal"):
    """Memory occupancy on a fixed, explicit scale."""
    if not 0 <= used <= capacity or capacity <= 0:
        raise ValueError("Memory requires 0 <= used <= capacity and positive capacity")
    yield Rect(key, x, y, w, h, r=h/2, fill="track", stroke="none")
    yield Rect(key+".fill", x, y, w*used/capacity, h, r=h/2, fill=color, stroke="none")


class Frame:
    def __init__(self, label, note, ms, tween):
        self.data = dict(label=label, note=note, ms=ms, tween=tween, items=[])
        self._ids = set()

    def add(self, *items):
        """Add primitives or iterables from your own component functions, in paint order."""
        for item in items:
            if not isinstance(item, dict):
                if isinstance(item, (str, bytes)):
                    raise TypeError("Use Text for string content")
                for part in item:
                    self.add(part)
                continue
            key = item["id"]
            if not isinstance(key, str) or not key or key in self._ids:
                raise ValueError(f"Missing or duplicate ID {key!r} in {self.data['label']}")
            self._ids.add(key)
            self.data["items"].append(item)
        return self


class _Figure:
    def __init__(self, title, topic, source, *, theme="light", badge="合成示例"):
        if not all(isinstance(s, str) and s.strip() for s in (title, topic, source)):
            raise ValueError("Specify a title, topic and source")
        if theme not in ("light", "dark"):
            raise ValueError("Choose a light or dark theme")
        self.data = dict(title=title, topic=topic, source=source, theme=theme, badge=badge)

    def _document(self, data):
        payload = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        template = _TEMPLATE.read_text(encoding="utf-8")
        for theme in ("light", "dark"):
            template = template.replace(f"/* palette:{theme} */", css_variables(theme))
        if template.count(_MARKER) != 1:
            raise ValueError("Missing player placeholder")
        return template.replace(_MARKER, _MARKER.replace("</script>", payload.replace("<", r"\u003c")+"</script>"))

    def save(self, path):
        """Write one offline document. Avoid replacing an existing figure."""
        document = self.html()
        with Path(path).open("x", encoding="utf-8", newline="\n") as output:
            output.write(document)
        return Path(path).resolve()


class Animation(_Figure):
    """A timed sequence of target states, optionally with switchable scenarios."""

    def __init__(self, title, topic, source, *, theme="light", badge="合成示例"):
        super().__init__(title, topic, source, theme=theme, badge=badge)
        self.data["variants"] = []

    def variant(self, name):
        if any(v["name"] == name for v in self.data["variants"]):
            raise ValueError(f"Duplicate variant: {name}")
        self.data["variants"].append(dict(name=name, steps=[]))

    def step(self, label, note, ms=2200, *, tween=None):
        if not self.data["variants"]:
            self.variant("默认")
        steps = self.data["variants"][-1]["steps"]
        if tween is None:
            tween = min(650, ms//2) if steps else 0
        if (type(ms) is not int or type(tween) is not int or not 0 <= tween < ms
                or (not steps and tween) or not str(label).strip()):
            raise ValueError("Use integer milliseconds, 0 <= tween < ms and first tween = 0")
        frame = Frame(label, note, ms, tween)
        steps.append(frame.data)
        return frame

    def html(self):
        variants = self.data["variants"]
        if not variants or any(not v["steps"] for v in variants):
            raise ValueError("Every variant needs at least one step")
        for variant in variants:
            for step in variant["steps"]:
                if not step["items"]:
                    raise ValueError(f"Empty step: {step['label']}")
        return self._document(self.data)
