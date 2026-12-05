import os

ENV = os.path.expanduser("~/.tenure.env")


def load():
    if os.path.exists(ENV):
        for line in open(ENV):
            k, sep, v = line.strip().partition("=")
            if sep and k and not k.startswith("#"):
                os.environ.setdefault(k, v.strip().strip('"'))


def claude():
    """The one client. With TENURE_BASE_URL set it talks to another Anthropic-compatible endpoint with a bearer token."""
    import anthropic
    load()
    alt = os.environ.get("TENURE_BASE_URL")
    if alt:
        token = os.environ["TENURE_AUTH_TOKEN"]
        for k in ("ANTHROPIC_BASE_URL", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_API_KEY"):
            os.environ.pop(k, None)
        return anthropic.Anthropic(auth_token=token, base_url=alt.rstrip("/"), max_retries=4, default_headers={"Accept-Encoding": "gzip"})
    key = os.environ.get("LLM_API_KEY") or os.environ.get("MODEL_API_KEY") or os.environ["ANTHROPIC_API_KEY"]
    for k in ("ANTHROPIC_BASE_URL", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_API_KEY"):
        os.environ.pop(k, None)
    return anthropic.Anthropic(api_key=key, base_url="https://api.anthropic.com", max_retries=4,
                               default_headers={"Accept-Encoding": "gzip"})
