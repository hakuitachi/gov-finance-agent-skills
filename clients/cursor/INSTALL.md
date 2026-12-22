# Cursor

1. Make `APIFY_TOKEN` available to Cursor (environment variable).
2. Copy [`mcp.json`](mcp.json) to `.cursor/mcp.json` in the project, or merge it into `~/.cursor/mcp.json` for all projects. Cursor resolves `${env:APIFY_TOKEN}` in headers.
3. Copy the repository's `SKILL.md` and `skills/` folder into your Cursor skills directory.
4. Open Cursor Settings → MCP and check that `apify` is enabled and lists its tools.

The server loads the five Actors as dedicated tools named `hakuitachi--<actor-name>`. The `tools` query parameter is the current documented selector; the older `actors` parameter / `--actors` flag still works and is merged into `tools`.

Never commit a real token. Keep `APIFY_TOKEN` in your environment.

After a run, read results with `get-dataset-items` using the `datasetId` from the run.
