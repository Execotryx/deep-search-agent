# Deep Search Agent

Deep Search investigates a question in Codex, traces claims to the observations behind them, looks for counterevidence and returns an answer with a [v1 evidence packet](.agents/skills/deep-search/references/contracts/packet.schema.json).

A [small named agent](.codex/agents/deep_search.toml) loads the [entry skill](.agents/skills/deep-search/SKILL.md). The entry can run directly and selects among five bundled methods for identity, origins, replication, corrections and coverage. The plugin and the named loader are independently installable. The loader requires access to the entry through the installed plugin or the paired project.

Deep Search and Research Investigator share this design. Neither product depends on the other. Any caller, including Research Investigator when explicitly asked, can request Deep Search through the host with the same ordinary question or [structured request](.agents/skills/deep-search/references/examples/request.json). There is no shared session, callback, registration or reverse invocation.

## Install in Codex

From the checkout, register the local marketplace and install the plugin.

```sh
codex plugin marketplace add . --json
codex plugin add deep-search@deep-search-tools --json
codex plugin list --json
```

Open a new Codex session outside the checkout. For example, attach the two-record [synthetic corpus](.agents/skills/deep-search/references/examples/timing-corpus.json) and ask the following.

> $deep-search:deep-search Did caching alone halve the runtime? Use only these two records. Return the cited answer and v1 packet.

The observed runtime changed from 8 s to 4 s when both settings changed. The effect of caching alone is unresolved. A useful next test measures caching-only and batching-only on the same workload.

In a trusted checkout, the project entry is `$deep-search`. To use the optional named agent outside the project, install the plugin and copy [deep_search.toml](.codex/agents/deep_search.toml) into your Codex home’s `agents/` directory, preserving any existing configuration. Ask Codex to delegate the question to `deep_search`. The loader identifies the missing entry if it cannot resolve this installation.

[dist/deep-search.zip](dist/deep-search.zip) contains the plugin manifest, six skills, operating procedure, schemas, examples and local controls. For portable CLI installation, extract the ZIP into an empty directory named `.agents` in a new folder. Copy [marketplace.json](.agents/plugins/marketplace.json) to `.agents/plugins/marketplace.json` in that folder and run the same marketplace commands from the folder. The ZIP itself has the standard plugin root. Rebuild with `python3 -B scripts/package.py`.

To remove the installation, run the following and remove only the optional loader copy you installed. Existing run history stays in place.

```sh
codex plugin remove deep-search@deep-search-tools --json
codex plugin marketplace remove deep-search-tools --json
```

## Run locally

The native [procedure](.agents/skills/deep-search/references/procedure.md) uses Codex's authorized tools for open-ended research. Native counts are advisory. Unknown activity stays unknown. The Python controls enforce budgets over immutable local fixtures and verify packet structure. Their deterministic reader handles literal observations and annotated measurements. General interpretation and live web access remain host capabilities.

Use Python 3.11+ with SQLite and the dependency in [requirements.txt](requirements.txt). With the prerequisite present, all checks below run without external network access or paid inference.

```sh
python3 -m pip install -r requirements.txt
skill=.agents/skills/deep-search
python3 -B "$skill/scripts/search.py" run \
  --request "$skill/references/examples/request.json" \
  --corpus "$skill/references/examples/timing-corpus.json" > packet.json
python3 -B "$skill/scripts/search.py" validate packet.json
python3 -B "$skill/scripts/search.py" run --text \
  --question "How did the recorded runtime change with both changes enabled?" \
  --corpus "$skill/references/examples/timing-corpus.json"
```

JSON is the default output. `--text` renders the same answer and next checks using the requested length. See [running and recovering investigations](docs/runner.md) for controlled corpus fields, disclosure restrictions, native traces and safe recovery.

## Verify the implementation

```sh
python3 -B -m unittest discover -v
python3 -B scripts/smoke.py
python3 -B scripts/evaluate.py > calibration.json
```

The smoke test needs Codex CLI, a writable temporary directory and loopback. It installs the packaged plugin in an empty profile, checks skill discovery, runs controlled examples, sends a scripted response through Codex, verifies the optional loader’s discovery and removes the installation. The calibration script pairs fixed and adaptive search on synthetic questions. See the [five-round review](docs/implementation-review.md), [compatibility matrix](docs/compatibility.md) and [evaluation report](docs/calibration.md).

## Validate the proposal

The [OpenSpec change](openspec/changes/add-deep-search-agent/proposal.md), [design](openspec/changes/add-deep-search-agent/design.md), [acceptance checklist](openspec/changes/add-deep-search-agent/tasks.md) and [earlier proposal review](openspec/changes/add-deep-search-agent/review.md) preserve the design history. The [bundled contracts](.agents/skills/deep-search/references/contracts) are compared byte-for-byte to the OpenSpec files in the release tests.

```sh
openspec validate add-deep-search-agent --strict --no-interactive
openspec validate --all --strict --no-interactive
openspec status --change add-deep-search-agent
python3 -B openspec/changes/add-deep-search-agent/check_examples.py -v
```

## Original research

The [study](deep-search-agent.md) and [reproduction archive](deep-search-checks.zip) remain unchanged. The active design supersedes the earlier suggestion of involving a second agent in the runtime. [Reproduction steps and results](docs/calibration.md) distinguish navigation, scripted protocol behavior and model evidence.
