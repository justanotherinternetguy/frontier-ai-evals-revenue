#!/bin/sh
# Run once by a person. Saves the keys from ~/.tenure.env into Valkyrie. Prints no key.
set -eu
. "$HOME/.tenure.env"
: "${MODAL_TOKEN_ID:?add MODAL_TOKEN_ID to ~/.tenure.env}"
: "${MODAL_TOKEN_SECRET:?add MODAL_TOKEN_SECRET (starts with as-) to ~/.tenure.env}"
: "${LLM_API_KEY:?add LLM_API_KEY to ~/.tenure.env}"
printf '{"MODAL_TOKEN_ID": "%s", "MODAL_TOKEN_SECRET": "%s", "runtime": "vm"}' "$MODAL_TOKEN_ID" "$MODAL_TOKEN_SECRET" | valk secret set modal-credentials
valk provider set modal modal-credentials
printf '%s' "$LLM_API_KEY" | valk secret set anthropic-key
valk provider list
valk secret list
