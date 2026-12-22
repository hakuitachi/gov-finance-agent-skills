# OpenAI Codex

1. Export your token: `export APIFY_TOKEN=...`
2. Merge [`config.toml`](config.toml) into `~/.codex/config.toml`. `bearer_token_env_var = "APIFY_TOKEN"` makes Codex send `Authorization: Bearer <token>` from that environment variable.
   For OAuth instead, omit `bearer_token_env_var`, then run `codex mcp login apify`.
3. Copy the repository's `SKILL.md` and `skills/` folder into `~/.codex/skills/gov-finance-agent-skills/`.
4. Run `codex mcp list` to confirm the server is configured.

Local stdio alternative: `codex mcp add apify --env APIFY_TOKEN=$APIFY_TOKEN -- npx -y @apify/actors-mcp-server --tools hakuitachi/eu-ted-tender-change-monitor,hakuitachi/uk-tenders-change-monitor,hakuitachi/sec-form-d-funding-monitor,hakuitachi/france-company-events-monitor,hakuitachi/academic-literature-mcp`

The server loads the five Actors as dedicated tools named `hakuitachi--<actor-name>`. The `tools` query parameter is the current documented selector; the older `actors` parameter / `--actors` flag still works and is merged into `tools`.

Never commit a real token. Keep `APIFY_TOKEN` in your environment.

After a run, read results with `get-dataset-items` using the `datasetId` from the run.
