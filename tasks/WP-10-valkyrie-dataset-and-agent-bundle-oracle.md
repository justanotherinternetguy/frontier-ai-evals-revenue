# WP-10 Valkyrie is the run path: dataset, agent bundle, pull script, oracle run

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.


**Owner:** sub-agent packager (lead session starts it unless someone claims it here), plus a person for the secrets. **Owns:** `build_dataset.py agent/ datasets/ valk_pull.py valk_setup.sh`. **Critical path:** every headline number comes from a Valkyrie run (`SPEC.md`, "Valkyrie is the run path"). **Waits on:** WP-00.

`build_dataset.py` and `agent/` exist but target the old scenario modules. Move them to task specs.

- One task folder per spec in `tenure.tasks("v1")` under `datasets/tenure-v1/<task id>/`: `task.toml`, `instruction.md`, `environment/Dockerfile` (python:3.13-slim-bookworm, copies the engine and `task.json` to `/app`), `tests/test.sh`, `tests/grade.py`, `solution/solve.sh`. Metadata in `task.toml`: suite, decision, bit, kind, seed, pair id.
- `tests/grade.py` trusts only the action list: it calls `tenure.replay(task, actions)` and writes `/logs/verifier/reward.json` and `reward.txt`. The reward JSON carries the per-decision verdicts.
- `solution/solve.sh` runs the reference policy and writes `record.json`.
- `agent/run_agent.py` calls the WP-09 runner. The engine files it needs are copied into the bundle by `build_dataset.py`.
- Local proof with the path overrides (`TENURE_APP`, `TENURE_TESTS`, `TENURE_VERIFIER`): solve then grade gives 1.0; an empty record gives 0.
- `valk_pull.py <run id> [<run id> ...]`: runs `valk run download`, reads each task's `reward.json` and `record.json`, and writes the result files of `SPEC.md` 4.5 into `results/v1/<model>/`, with the Valkyrie run id inside each file. Trial numbers come from the run's label (`v1-t0`, `v1-t1`, `v1-t2`).
- Then: `valk agent push ./agent`, `valk dataset push tenure/tenure-v1 datasets/tenure-v1 --tag v1`, an oracle run over the whole dataset (`valk run start --agent oracle --dataset tenure/tenure-v1 --provider modal`), then one cheap model on two tasks (`--agent tenure-agent --model anthropic/claude-haiku-5-5 --task-range 0:2 -s ANTHROPIC_API_KEY anthropic-key`).
- Write the exact commands for the headline runs into `reproduce.py` once they are known to work: one `valk run start` per model and trial with `--label v1-t<trial>`.

**Needs a person, first thing.** Add `MODAL_TOKEN_SECRET` (the `as-...` half of the Modal token) to `~/.tenure.env`, then run `sh valk_setup.sh` once. It saves the Modal credentials and the model key in Valkyrie and prints no key. An AI session does not type keys into a third-party service, so a person runs it. Until this is done nothing can run on Valkyrie; everything else in this package can still be built and proven locally.

**Done when** the oracle run shows reward 1.0 on every task on Valkyrie, one model task has run end to end, `valk_pull.py` has turned that run into result files, and the run ids are pasted here.
