# Tenure: a simulated office

Plan and reasons: `PLAN.md`. Reading behind it: `FINDINGS.md`. Log: `NOTES.md`.

| File | What it is |
| --- | --- |
| `office.py` | The kernel: clock, event queue, mail, chat, CRM, calendar, files, tool calls with time costs, reward ledger, save and restore |
| `day1.py` | One scripted day: seven work messages, a customer call, noise scaled by a load dial, the reward rules |
| `agents.py` | Three scripted agents: priority order, inbox order, do nothing |
| `run.py` | Runs the scripted agents over loads and seeds, checks replay and restore |
| `serve.py`, `desk.py`, `admin.py` | The office over local HTTP, a command-line client for an agent, and the operator's reset and score |
| `llm_agent.py` | Drives the office with a model behind an OpenAI-compatible endpoint |

Scripted check:

```bash
python3 run.py
```

A model through a command line (operator resets and reads the score, the agent only gets `desk.py`):

```bash
python3 serve.py 48731 <admin-token>
```

```bash
python3 admin.py 48731 <admin-token> reset 0 2
```

```bash
DESK_PORT=48731 python3 desk.py help
```

```bash
python3 admin.py 48731 <admin-token> score
```

A hosted model:

```bash
LLM_BASE_URL=https://host/v1 LLM_MODEL=name LLM_API_KEY=key python3 llm_agent.py 0 2
```

In code: `Office(day1, seed, load)`, then `reset()` and `step({"tool": ..., "args": {...}})`, which returns observation, reward, done and info.
