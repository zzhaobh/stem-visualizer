# Install STEM Visualizer

## Install the standalone skill

When the user asks you to install STEM Visualizer, perform these steps yourself. Use the standalone HTML skill by default. Leave host profiles, project dependencies and system packages untouched.

1. **Choose one destination.** Before changing directories, resolve the user's project root and check which skills folders your agent actually scans. Honor the requested scope. Prefer the project's `.agents/skills` if supported. For a personal install, use the current agent's configured skills folder, such as `~/.codex/skills` or `~/.dsh/skills`. Set `skills_parent` to the absolute path of that folder, excluding `stem-visualizer`. If you cannot identify a supported location, ask for the missing host or directory.
2. **Check for an existing skill.** If `stem-visualizer` is already active or the target exists, preserve it. For a trusted standalone copy, use its directory as `skill` and go straight to verification. If the copy is incomplete or differs from the requested version, compare with a temporary export and report the differences before replacing anything. Avoid duplicate installations.
3. **Get the source.** Check `node --version` for Node.js 20+. If unavailable, report the prerequisite before changing the user's environment. Reuse a trusted checkout or run the following in a fresh temporary directory. The command examples use a POSIX shell. Adapt paths and variable syntax to the local shell.

```sh
git clone --depth 1 --branch main https://github.com/zzhaobh/stem-visualizer.git
cd stem-visualizer
```

4. **Export once.** Inspect [SKILL.md](SKILL.md) and [the exporter](scripts/export-skill.mjs) in that checkout. Run the command below with the parent selected in step 1. No npm install is needed.

```sh
skill="$(node scripts/export-skill.mjs "$skills_parent")" && test -s "$skill/SKILL.md"
```

The exporter creates `stem-visualizer/`. Keep the absolute path in `skill` for the next commands. If each command runs in a new shell, print the path with `echo "$skill"` in the export step and reuse it explicitly. If the command fails, diagnose the error. Never delete an existing directory to make the export succeed.

## Verify the installed copy

In a fresh writable folder outside the checkout and skills directory, run **one** demo using the installed path. Keep the result somewhere the user can open after cleanup. Choose a new output name if needed.

With Python 3.9+ and its standard library, generate the wavelength experiment.

```sh
python3 -I "$skill/examples/waves.py" waves.html
demo="$PWD/waves.html"
```

If Python is unavailable, use the Node.js storyboard instead.

```sh
node "$skill/scripts/stem-visualizer.mjs" render --input "$skill/examples/spark.json" --output-dir "$PWD/first-spark"
demo="$PWD/first-spark/animation.html"
```

Check that the HTML file is nonempty. With Chrome, Chromium or Edge available, run the [browser check](docs/html-authoring.md).

```sh
test -s "$demo" && node "$skill/scripts/verify-html.mjs" "$demo"
```

Check your agent's skill list for `stem-visualizer`. Report the installation path, a link to the demo, the browser check result and whether the skill is visible in this session. If discovery needs a reload, explain how to refresh it. If you could not run a check, mark it unverified.

For GIF output only, see [isolated Python environments](docs/environment.md) and `render --format gif`. Review a setup dry run and explain downloads before requesting authorization. Native package changes require separate permission. Keep host Python and project training environments untouched.

## Optional DSH Host integration

Use only when the user requests the plugin's session storage, revision checks or Host tool. Both modes use the same skill name. Avoid installing both in one scope.

1. Inspect `package.json`, `cordis.patch.yml`, `index.js`, `runtime.js` and the setup scripts in the full checkout. Use DSH `plugin_manager` to install that directory as a bundle. Check the application result. Leave profile composition and package files alone.
2. Confirm activation of the bundled `stem-visualizer` skill and `gif_creator` Host tool. No Web UI or slash command is provided. Use `gif_creator {"action":"environment"}` and `node scripts/doctor.mjs` for cached dependencies. See [environment setup](docs/environment.md) for isolated setup and interpreter overrides.
3. Follow the bundled skill in [assets/stem-visualizer.md](assets/stem-visualizer.md). Verify an actual render and session publication. Report activation, imports and output verification separately. Stop on unsafe redirects or invalid manifests. Never modify the signed runtime, credentials or security controls.
