# Claude Code

1. Put your Apify API token in the environment: `export APIFY_TOKEN=...`
2. Either run:

   ```bash
   claude mcp add --transport http apify "https://mcp.apify.com?tools=hakuitachi/eu-ted-tender-change-monitor,hakuitachi/uk-tenders-change-monitor,hakuitachi/sec-form-d-funding-monitor,hakuitachi/france-company-events-monitor,hakuitachi/academic-literature-mcp" \
     --header "Authorization: Bearer ${APIFY_TOKEN}"
   ```

   or copy [`mcp.json`](mcp.json) to the project root as `.mcp.json` (Claude Code expands `${APIFY_TOKEN}` from the environment).
3. Copy the repository's `SKILL.md` and `skills/` folder into `.claude/skills/gov-finance-agent-skills/` (project) or `~/.claude/skills/gov-finance-agent-skills/` (user).
4. Run `/mcp` in Claude Code and check that `apify` is connected.

Local stdio alternative: `claude mcp add --env APIFY_TOKEN=$APIFY_TOKEN --transport stdio apify -- npx -y @apify/actors-mcp-server --tools hakuitachi/eu-ted-tender-change-monitor,hakuitachi/uk-tenders-change-monitor,hakuitachi/sec-form-d-funding-monitor,hakuitachi/france-company-events-monitor,hakuitachi/academic-literature-mcp`

The server loads the five Actors as dedicated tools named `hakuitachi--<actor-name>`. The `tools` query parameter is the current documented selector; the older `actors` parameter / `--actors` flag still works and is merged into `tools`.

Never commit a real token. Keep `APIFY_TOKEN` in your environment.

After a run, read results with `get-dataset-items` using the `datasetId` from the run.
