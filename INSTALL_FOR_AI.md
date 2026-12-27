# Install STEM Visualizer

## Standalone HTML skill

1. Inspect the checkout and [SKILL.md](SKILL.md). For custom animation, ordinary Python 3.9+ runs the authoring library. For JSON storyboards, Node.js 20+ is sufficient. Either path produces a standalone HTML document. No npm install, native rendering dependencies or DSH configuration are required.
2. If the user requests installation, choose one supported skills directory. From the repository, run `node scripts/export-skill.mjs /absolute/path/to/project/.agents/skills` with the chosen parent. Preserve any same-name installation and compare with a staged export. For direct development, use the checkout without installing.
3. Set `skill` to the absolute directory printed by the exporter or the checkout root. From an unrelated writable workspace, choose a sample and a new output name.

```sh
python3 -I "$skill/examples/moe.py" moe.html
node "$skill/scripts/stem-visualizer.mjs" render --input "$skill/examples/spark.json" --output-dir "$PWD/first-spark"
node "$skill/scripts/verify-html.mjs" moe.html first-spark/animation.html
```

4. Run the [browser check](docs/html-authoring.md) and open the actual output. Try changing Top-K and verify the number of expert assignments. Confirm agent discovery separately from generation and playback.
5. Only for GIF output, use [isolated Python environments](docs/environment.md) and `render --format gif`. Review a setup dry run and explain downloads before requesting authorization. Native package changes require separate permission. Keep host Python and project training environments untouched.

## Optional DSH Host integration

Use only when the user requests the plugin's session storage, revision checks or Host tool. Both modes use the same skill name. Avoid installing both in one scope.

1. Inspect `package.json`, `cordis.patch.yml`, `index.js`, `runtime.js` and the setup scripts in the full checkout. Use DSH `plugin_manager` to install that directory as a bundle. Check the application result. Leave profile composition and package files alone.
2. Confirm activation of the bundled `stem-visualizer` skill and `gif_creator` Host tool. No Web UI or slash command is provided. Use `gif_creator {"action":"environment"}` and `node scripts/doctor.mjs` for cached dependencies. See [environment setup](docs/environment.md) for isolated setup and interpreter overrides.
3. Follow the bundled skill in [assets/stem-visualizer.md](assets/stem-visualizer.md). Verify an actual render and session publication. Report activation, imports and output verification separately. Stop on unsafe redirects or invalid manifests. Never modify the signed runtime, credentials or security controls.
