import os

ENV = os.path.expanduser("~/.tenure.env")


def load():
    if os.path.exists(ENV):
        for line in open(ENV):
            k, sep, v = line.strip().partition("=")
            if sep and k and not k.startswith("#"):
                os.environ.setdefault(k, v.strip().strip('"'))


def claude():
    import anthropic
    load()
    key = os.environ.get("LLM_API_KEY") or os.environ.get("MODEL_API_KEY") or os.environ["ANTHROPIC_API_KEY"]
    for k in ("ANTHROPIC_BASE_URL", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_API_KEY"):
        os.environ.pop(k, None)
    return anthropic.Anthropic(api_key=key, base_url="https://api.anthropic.com", max_retries=4,
                               default_headers={"Accept-Encoding": "gzip"})
