# DSL reference/import v1

Use `node scripts/stem-visualizer.mjs compile --input draft.json --output storyboard.json`. The draft is a JSON object. For example,

```json
{
  "language": "mermaid",
  "code": "flowchart LR\nA[Input]\nB[Output]\nA --> B",
  "title": "Input to output",
  "summary": "The diagram declares a single directed edge.",
  "durationSeconds": 5
}
```

Without `--output`, the CLI prints the storyboard, warnings and capabilities as JSON. With `--output`, it creates a new storyboard file and prints its path, warnings and capabilities. Review the result before rendering. The optional Host tool takes the same object under `draft`.

The parser in dsl.js rejects unsupported statements and properties. It never resolves external assets or evaluates expressions. Text graphs have 2–6 nodes, up to 12 edges and a duration of 3–30 seconds. The exact input DSL supplies the source and evidence. Labels and arrows describe the declared graph. Additional evidence is required for causal claims. Imports produce progressive reveals.

Mermaid: flowchart LR|TD|TB; standalone id["label"] or id[label]; id --> id optionally |label| (nodes must separately declared); no styles/subgraphs/scripts.
PlantUML: @startuml/@enduml, rectangle "label" as id, id --> id : label; no sequence/import/macros.
D2: id: "label"; id -> id optionally : "label"; no nested groups/styles/imports.
Vega: constrained actual Vega v5 schema, inline single dataset values, one rect(bar) or line mark, categorical x scale and quantitative y scale, field labels via axes, marks encode.update x/y and bar y2 value0 (bar width via band scale). No signals/expressions/transforms/data.url. Two–12 categories,one series, finite values,bars zero baseline; data order preserved. Exact allowed fields gate rejects unsupported declarations instead of dropping them. Vega-Lite NOT accepted as Vega.

Preserve grouping, sequence and scale when choosing an import. If a subset cannot represent the source, explain what would be lost. See [visual vocabulary](visual-vocabulary.md).
