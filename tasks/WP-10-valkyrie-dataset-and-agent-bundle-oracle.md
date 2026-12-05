# WP-10 Valkyrie dataset and agent bundle, oracle run

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.


**Owner:** sub-agent packager (lead session starts it unless someone claims it here), plus a person for the secrets. **Owns:** `build_dataset.py agent/ datasets/`. **Waits on:** WP-00.

`build_dataset.py` and `agent/` exist but target the old scenario modules. Move them to task specs.

- One task folder per spec in `tenure.tasks("v1")` under `datasets/tenure-v1/<task id>/`: `task.toml`, `instruction.md`, `environment/Dockerfile` (python:3.13-slim-bookworm, copies the engine and `task.json` to `/app`), `tests/test.sh`, `tests/grade.py`, `solution/solve.sh`. Metadata in `task.toml`: suite, decision, bit, kind, seed, pair id.
- `tests/grade.py` trusts only the action list: it calls `tenure.replay(task, actions)` and writes `/logs/verifier/reward.json` and `reward.txt`. The reward JSON carries the per-decision verdicts.
- `solution/solve.sh` runs the reference policy and writes `record.json`.
- `agent/run_agent.py` calls the WP-09 runner. The engine files it needs are copied into the bundle by `build_dataset.py`.
- Local proof with the path overrides (`TENURE_APP`, `TENURE_TESTS`, `TENURE_VERIFIER`): solve then grade gives 1.0; an empty record gives 0.
- Then: `valk agent push ./agent`, `valk dataset push tenure/tenure-v1 datasets/tenure-v1 --tag v1`, an oracle run on two tasks, then one cheap model on one task.

**Needs a person.** The Modal provider needs the Modal token secret, saved with `valkyrie secret set modal-credentials` and `valkyrie provider set modal modal-credentials`, and the model key saved as the secret `anthropic-key`. An AI session does not type keys into a third-party service; a person runs those three commands.

**Done when** the oracle run shows reward 1.0 on Valkyrie and its run id is pasted here.
