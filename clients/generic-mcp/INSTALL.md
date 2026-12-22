# Generic MCP clients

[`mcp.json`](mcp.json) contains two entries; use one:

- `apify`: Streamable HTTP at `https://mcp.apify.com?tools=hakuitachi/eu-ted-tender-change-monitor,hakuitachi/uk-tenders-change-monitor,hakuitachi/sec-form-d-funding-monitor,hakuitachi/france-company-events-monitor,hakuitachi/academic-literature-mcp`. Replace `<APIFY_TOKEN>` with your token, or use your client's secret/environment mechanism.
- `apify-stdio`: local server via `npx -y @apify/actors-mcp-server --tools ...` with `APIFY_TOKEN` in `env` (needs Node.js).

Clients that support MCP OAuth can connect to `https://mcp.apify.com` without a token in the config and sign in on first connection.

Copy `SKILL.md` and `skills/` wherever your agent loads Agent Skills, or paste the relevant skill into the system prompt.

The server loads the five Actors as dedicated tools named `hakuitachi--<actor-name>`. The `tools` query parameter is the current documented selector; the older `actors` parameter / `--actors` flag still works and is merged into `tools`.

Never commit a real token. Keep `APIFY_TOKEN` in your environment.

After a run, read results with `get-dataset-items` using the `datasetId` from the run.
