# WP-13 Second model family through an OpenAI-compatible endpoint

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.


**Owner:** partner and their AI. **Owns:** `llm_agent.py`. **Waits on:** WP-09.

Only Claude models are wired in. A second family makes "results tell models apart" much stronger.

- `llm_agent.py` holds an older tool loop for OpenAI-compatible chat endpoints. Bring it to the same shape as the WP-09 runner: `run(task, model, trial)`, the same prompt from the world, the same step cap, the same record and result files.
- Read the endpoint and key from `~/.tenure.env` (`OPENAI_BASE_URL`, `OPENAI_API_KEY`, or whatever the provider needs). No keys in the repo.
- Add the models to `sweep.py` by a prefix on the model name, for example `openai:gpt-...`.

**Done when** one non-Claude model writes valid result files for the alone suite at seed 0.
