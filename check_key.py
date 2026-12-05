import sys

import anthropic

import keys

client = keys.claude()
for model in sys.argv[1:] or ["claude-haiku-5-5"]:
    try:
        r = client.messages.create(model=model, max_tokens=64, messages=[{"role": "user", "content": "Reply with the single word: ready"}])
        text = "".join(b.text for b in r.content if b.type == "text")
        print(model, "ok", repr(text[:40]), r.stop_reason, "in", r.usage.input_tokens, "out", r.usage.output_tokens)
    except anthropic.AuthenticationError as e:
        print(model, "auth failed:", e.message)
    except anthropic.PermissionDeniedError as e:
        print(model, "permission denied:", e.message)
    except anthropic.NotFoundError as e:
        print(model, "not found:", e.message)
    except anthropic.RateLimitError as e:
        print(model, "rate limited:", e.message)
    except anthropic.APIStatusError as e:
        print(model, "status", e.status_code, e.message)
    except anthropic.APIConnectionError as e:
        print(model, "connection error:", e)
