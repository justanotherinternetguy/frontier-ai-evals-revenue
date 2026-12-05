# WP-09 Model runner on task specs, result files, parallel sweep

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.


**Owner:** sub-agent runner (lead session starts it unless someone claims it here). **Owns:** `claude_agent.py sweep.py`. **Waits on:** WP-00.

Today `claude_agent.run(scenario, model, seed, load, err)` drives an old scenario module. Change it to take a task spec.

- `claude_agent.run(task, model, trial=0)` builds the world with `tenure.make(task)`, runs the tool loop, and returns the record (`SPEC.md` 4.5). Keep the loop as it is: official `anthropic` SDK, `client.messages.create`, top-level `cache_control`, `output_config={"effort": "medium"}`, no `temperature`, no `thinking` parameter, the response content appended back unchanged, all tool results in one user message. Keep `keys.claude()` as the only way a client is made.
- After the loop, grade with `tenure.replay(task, actions)` and write the result file to `results/v1/<model>/<task id>__t<trial>.json`.
- `sweep.py`: `python3 sweep.py --models a,b --suite alone|seat|all --trials 3 --workers 8 [--only optout] [--seeds 0]`. Skips finished files. Prints one line per run. Prints total tokens at the end.
- Same step cap and same prompt for every model. The prompt comes from the world; the runner adds nothing about the task.
- Record each model's `usage`. Stop a run that errors and write the error into the result with `stop` set, so analysis can exclude it.

**Done when** one run of `claude-haiku-5-5` on `alone-optout-A-s0` writes a valid result file and replaying its actions gives the same reward. That single run is the only model run allowed before the freeze.
