"""Dependency-free semantic and authoring checks."""
import json
import math
import tempfile
import unittest
from pathlib import Path

from examples import fsdp, grpo, moe, grpo_ruler, moe_balance, math_gallery, waves
from stemviz.mathviz import Experiment, NumberLine, Plane, barycenter, softmax
from stemviz import Animation, Arrow, Circle, GPU, Memory, PathShape, Tensor, Text, Token, palette


def elements(frame):
    return {item["id"]: item for item in frame["items"]}


class AuthoringTests(unittest.TestCase):
    def test_static_artwork_gets_an_independent_copy_of_the_player_colors(self):
        copy = palette()
        copy["paper"] = "#000000"
        self.assertEqual(palette()["paper"], "#f5f3ee")
        self.assertNotEqual(palette("dark")["paper"], palette()["paper"])

    def test_figure_is_portable_data_with_escaped_source_and_exclusive_output(self):
        source = "</script><script>alert(2)</script>"
        a = Animation("title", "topic", source)
        a.step("one", "sample").add(Circle("c", 80, 80, 6), PathShape("p", "M30 50L80 50"),
                                    Arrow("arr", 50, 70, 100, 70), Text("label", 150, 65, source))
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "render.html"
            a.save(file)
            text = file.read_text(encoding="utf-8")
            self.assertNotIn(source, text)
            data = json.loads(text.split('id="film">', 1)[1].split("</script>", 1)[0])
            self.assertEqual(data["source"], source)
            with self.assertRaises(FileExistsError):
                a.save(file)

    def test_bad_timing_or_ids_and_invalid_dimensions(self):
        a = Animation("A", "topic", "synthetic")
        for ms, tween in ((0, 0), (200, 200), (100, 1), (100, -1), (123.5, 0)):
            with self.assertRaises(ValueError):
                a.step("invalid", "", ms, tween=tween)
        f = a.step("valid", "note")
        with self.assertRaises(ValueError):
            a.html()
        f.add(Token("T", 70, 70, "ok"))
        with self.assertRaises(ValueError):
            f.add(Text("T", 160, 100, "duplicate"))
        with self.assertRaises(ValueError):
            list(Tensor("W", 0, 0, [[1, 2], [1]]))
        with self.assertRaises(ValueError):
            list(Memory("M", 0, 0, 5, 4))
        f.add(Circle("c", math.inf, 10, 3))
        with self.assertRaises(ValueError):
            a.html()

    def test_custom_component_generator(self):
        a = Animation("custom", "flow", "synthetic")
        frame = a.step("one", "note")
        frame.add(GPU("g", 20, 40, "GPU 0"), (Token(str(i), 350+i*120, 120, str(i)) for i in range(5)))
        self.assertEqual(elements(frame.data)["4"]["x"], 830)

    def test_grpo_values_and_zero_variance(self):
        mu, std, values = grpo.advantages([1, 0, .5, 1])
        self.assertEqual(mu, .625)
        self.assertAlmostEqual(std, math.sqrt(.171875))
        self.assertAlmostEqual(sum(values), 0)
        self.assertEqual(grpo.advantages([.5]*4)[2], [0]*4)
        variants = grpo.build().data["variants"]
        self.assertEqual([elements(v["steps"][-1])["v2"]["text"] for v in variants],
                         ["-0.302", "-1.732", "+0.000"])

    def test_fsdp_ownership_memory_and_arithmetic(self):
        for n, variant in zip((4, 2), fsdp.build().data["variants"]):
            states = [elements(f) for f in variant["steps"]]
            for i in range(n):
                for step, state in enumerate(states):
                    full = step in (1, 3)
                    owned = [j for j in range(n) if f"w{i}.{j}" in state]
                    self.assertEqual(owned, list(range(n)) if full else [i])
                    self.assertEqual(state[f"mem{i}.fill"]["w"], 122 if full else 122/n)
                col = [int(states[4][f"grad{r}.{i}"]["text"]) for r in range(n)]
                self.assertEqual(sum(col)/n, int(states[5][f"grad{i}.{i}"]["text"]))

    def test_top_k_and_sparse_assignments(self):
        for k, v in zip((2, 1), moe.build().data["variants"]):
            end = elements(v["steps"][-1])
            for i, row in enumerate(moe.LOGITS):
                weights = moe.route(row, k)
                self.assertAlmostEqual(sum(weights.values()), 1)
                selected = {j for j in range(4) if f"packet{i}.{j}" in end}
                self.assertEqual(selected, set(sorted(range(4), key=row.__getitem__, reverse=True)[:k]))
                self.assertEqual(selected, set(weights))
        self.assertAlmostEqual(moe.route(moe.LOGITS[0], 2)[0], .73105858)


class MathTests(unittest.TestCase):
    def test_wavelength_halves_on_a_fixed_distance_axis(self):
        lab = waves.build()
        self.assertEqual(len(lab.samples), 101)
        for i, sample in enumerate(lab.samples):
            marks = elements(sample.data)
            start = marks["wave.start"]["x"]
            self.assertEqual(start, marks["ref.start"]["x"])
            reference = marks["ref.end"]["x"] - start
            self.assertAlmostEqual(marks["wave.end"]["x"] - start, reference / (1 + i/100))
        self.assertEqual(lab.samples[-1].readings["length"], "2.00 m")

    def test_fixed_reward_and_geometric_proof(self):
        lab = grpo_ruler.build()
        self.assertEqual(len(lab.samples), 101)
        for i, sample in enumerate(lab.samples):
            d = i/200
            bar = elements(sample.data)["distance"]
            self.assertAlmostEqual((bar["x2"]-bar["x"])/222, -.125/(math.sqrt(3/64+d*d/2)+1e-6))
            lines = elements(sample.panels["proof"].data)
            squared = lambda edge: (edge["x2"]-edge["x"])**2+(edge["y2"]-edge["y"])**2
            self.assertAlmostEqual(squared(lines["op"]), squared(lines["om"])+squared(lines["mp"]))
            squares = elements(sample.panels["area"].data)
            self.assertAlmostEqual(squares["sq4"]["w"]**2, sum(squares[f"sq{j}"]["w"]**2 for j in range(4))/4)

    def test_gallery_creates_new_offline_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/"gallery"
            index = math_gallery.gallery(root)
            for name in ["grpo", "moe", *math_gallery.TOPICS]:
                self.assertTrue((root/(name+".html")).is_file())
                self.assertIn(f'href="{name}.html"', index.read_text(encoding="utf-8"))
            with self.assertRaises(FileExistsError):
                math_gallery.gallery(root)

    def test_mix_point_lies_on_segment_and_endpoints_are_reachable(self):
        lab = moe_balance.build()
        for i, sample in enumerate(lab.samples):
            marks = elements(sample.data)
            a, b, p = (tuple(marks[name][k] for k in ("x", "y")) for name in ("left", "right", "mix"))
            self.assertAlmostEqual(math.dist(a, p)/math.dist(a, b), i/100)
            self.assertAlmostEqual(math.dist(a, p)+math.dist(p, b), math.dist(a, b))

    def test_gallery_symmetry_and_limits(self):
        labs = {name: builder() for name, builder in math_gallery.TOPICS.items()}
        attention = labs["attention"].samples
        self.assertEqual(attention[50].readings["out"], "3.000")
        self.assertEqual(attention[0].readings["a"], attention[-1].readings["b"])
        layer = labs["layernorm"].samples
        self.assertTrue(all(s.readings["out"] == layer[0].readings["out"] for s in layer))
        ppo = labs["ppo"].samples
        self.assertEqual(ppo[0].readings["l"], "0.50 / -0.80")
        self.assertEqual(ppo[-1].readings["l"], "1.20 / -1.50")
        self.assertEqual(elements(labs["muon"].samples[-1].data)["oval0"]["rx"], 138)
        for lab in labs.values():
            self.assertLess(len(lab.html().encode()), 250000)

    def test_domains_invariants_and_data_only_serialization(self):
        self.assertEqual(softmax([10002, 10001, 10000]), softmax([2, 1, 0]))
        self.assertEqual(Plane(5, 5, 2)(1, 1), (7, 3))
        for fn in [lambda: softmax([1], 0), lambda: barycenter([(1,), (2,)], [-1, 2]),
                   lambda: NumberLine(10, 50, 0, 0), lambda: Plane(0, 0, math.inf)]:
            with self.assertRaises(ValueError):
                fn()
        unsafe = "</script><script>alert(1)</script>"
        lab = Experiment("title", "math", "source", question=unsafe, control="n",
                         terms={"x": ("x", "term", "blue")}, equation=["x"], challenge=("why?", "test"))
        s = lab.sample("first", {"x": 1}, unsafe)
        with self.assertRaisesRegex(ValueError, "first.*identity"):
            s.check("identity", 1, 2)
        with self.assertRaises(ValueError):
            s.check("finite", math.nan, 2)
        with self.assertRaises(ValueError):
            lab.sample("bad", {}, "")
        s.add(Circle("dot", 22, 33, 5, term="x"))
        other = lab.sample("second", {"x": 2}, "").add(Circle("dot", 44, 33, 5, term="x"))
        self.assertNotIn(unsafe, lab.html())
        other.add(Text("extra", 20, 20, "oops"))
        with self.assertRaisesRegex(ValueError, "stable"):
            lab.html()


if __name__ == "__main__":
    unittest.main()
