# ApiClay Extension for Gemini CLI and Antigravity (MCP Server)

Connect Gemini CLI and Antigravity to REST APIs, URL extraction, Client Apps, monitors, and websets via 18 ApiClay MCP tools.

## Why Use ApiClay with Gemini CLI and Antigravity

Terminal agents work best when they can inspect real API contracts and pull fresh external data without writing custom wrappers first. This extension connects Gemini directly to ApiClay's POST-only, stateless MCP server (`https://api.apiclay.com/v1/mcp`):

- **One keychain API key for every API:** Search public approved APIs and your private APIs, inspect endpoint parameters and pricing, and run synchronous or async live calls from the terminal.
- **Automatic refunds on failed calls:** Billing uses vendor trial requests first, then your plan, then pay-as-you-go credits, and automatically refunds failed requests.
- **Dedicated URL extraction and async execution:** Extract 1 to 20 URLs into Markdown, JSON, text, links, semantic trees, or intercepted XHR JSON with `apiclay_extract_url`, and run slow routes asynchronously with `X-ApiClay-Async: true`.
- **Client Apps, scheduled monitors, batch websets, and API publishing:** Provision public `app_...` IDs for vendor APIs in web/mobile code, schedule webhook change monitors, run up to 10,000-row batch enrichments, and import/publish API listings.

## Key Features

- **Native Gemini CLI extension manifest:** [`gemini-extension.json`](gemini-extension.json) configures Streamable HTTP via `httpUrl`, loads [`GEMINI.md`](GEMINI.md) automatically via `contextFileName`, and prompts for `APICLAY_API_KEY` as a `sensitive: true` OS keychain setting.
- **Antigravity plugin files:** [`plugin.json`](plugin.json) and [`mcp_config.json`](mcp_config.json) let `agy plugin install` add the ApiClay server and the four skills. [`mcp.json`](mcp.json) is a portable Streamable HTTP definition for other MCP clients.
- **Four custom TOML slash commands:** [`commands/apiclay/discover.toml`](commands/apiclay/discover.toml) (`/apiclay:discover`), [`commands/apiclay/extract.toml`](commands/apiclay/extract.toml) (`/apiclay:extract`), [`commands/apiclay/client-app.toml`](commands/apiclay/client-app.toml) (`/apiclay:client-app`), and [`commands/apiclay/automate.toml`](commands/apiclay/automate.toml) (`/apiclay:automate`).
- **Playbook and four on-demand skills:** [`GEMINI.md`](GEMINI.md) plus [`skills/get-started/SKILL.md`](skills/get-started/SKILL.md), [`skills/client-apps/SKILL.md`](skills/client-apps/SKILL.md), [`skills/url-extract/SKILL.md`](skills/url-extract/SKILL.md), and [`skills/monitors-websets/SKILL.md`](skills/monitors-websets/SKILL.md) cover all 18 ApiClay MCP tools.

## Common Use Cases

- **API discovery and schema comparison in the CLI:** Run `/apiclay:discover` to locate marketplace APIs by category or datasource type and compare route contracts for free.
- **Turn web pages into LLM-ready Markdown or JSON:** Run `/apiclay:extract` to invoke `apiclay_extract_url` for single or up to 20 URLs with static or JS rendering.
- **Run slow API calls without timing out:** Pass header `X-ApiClay-Async: true` to `apiclay_call_api` (all slow routes except `path: "extract"`) and poll `vendor: "apiclay"`, `path: "runs/<run_id>"` until `done: true`.
- **Generate frontend and mobile apps backed by Client Apps:** Run `/apiclay:client-app` to create scoped `app_...` IDs for vendor APIs (`apiclay/extract` cannot be added to Client Apps and returns `ROUTE_NOT_ALLOWED_IN_APPS`) and wire `@apiclay/web` (`'use client'` in Next.js) or mobile SDKs.
- **Manage monitors, batch websets, and API publishing:** Run `/apiclay:automate` to configure webhook monitors (`apiclay_monitor_create`), launch batch websets (`apiclay_webset_create`), or parse specs (`apiclay_import_spec`) and publish listings (`apiclay_api_create`).

## Quick Start and Installation

### 1. Install in Gemini CLI

Link a local clone of this repository:

```sh
gemini extensions link .
```

Or install directly from GitHub:

```sh
gemini extensions install https://github.com/apiclay/apiclay-gemini-cli
```

During installation, Gemini CLI reads `settings` from `gemini-extension.json` and prompts for **ApiClay API Key** (`APICLAY_API_KEY`), saving it in your OS keychain. Generate your buyer key at [ApiClay Dashboard -> API Keys](https://apiclay.com/dashboard/keys).

To supply the key for one terminal session without echoing it:

```sh
(
  printf 'ApiClay API key: ' >&2
  IFS= read -rs APICLAY_API_KEY || exit 1
  printf '\n' >&2
  export APICLAY_API_KEY
  gemini
)
```

### 2. Install in Antigravity

Install the extension directly:

```sh
agy plugin install .
```

Then open `/plugin` in Antigravity, turn on **ApiClay** if it is off, and when asked paste your buyer key from [ApiClay Dashboard -> API Keys](https://apiclay.com/dashboard/keys).

Or merge `mcp.json` into `~/.gemini/config/mcp_config.json` with `APICLAY_API_KEY` exported in your environment, then verify the server with `/mcp`.

Test the setup with `/apiclay:discover weather` in Gemini CLI, or ask in either tool:

> "Use ApiClay to list up to three available APIs. Discovery only, do not execute any route."

## Configuration and Working Examples

### `gemini-extension.json` (Gemini CLI)

```json
{
  "name": "apiclay",
  "version": "1.0.0",
  "contextFileName": "GEMINI.md",
  "mcpServers": {
    "apiclay": {
      "httpUrl": "https://api.apiclay.com/v1/mcp",
      "headers": {
        "Authorization": "Bearer ${APICLAY_API_KEY}"
      },
      "timeout": 120000
    }
  },
  "settings": [
    {
      "name": "ApiClay API Key",
      "envVar": "APICLAY_API_KEY",
      "sensitive": true
    }
  ]
}
```

### `mcp.json` (Antigravity and Portable MCP Clients)

```json
{
  "mcpServers": {
    "apiclay": {
      "type": "http",
      "url": "https://api.apiclay.com/v1/mcp",
      "headers": {
        "Authorization": "Bearer ${APICLAY_API_KEY}"
      }
    }
  }
}
```

### Included MCP Tools (18)

| Tool | Category | Billing / Action | Purpose |
| --- | --- | --- | --- |
| `apiclay_search_apis` | Discovery | Free | Search public approved APIs and private APIs you own by `query`, `category`, `datasource_type`, or `limit` (1-50). |
| `apiclay_describe_api` | Discovery | Free | Inspect a vendor's routes or tables, HTTP methods, paths, public parameters, delivery hints, and pricing. |
| `apiclay_call_api` | Execution | Billed | Call `/v1/api/<vendor>/<path>` or run slow routes asynchronously with header `X-ApiClay-Async: true`. |
| `apiclay_extract_url` | Extraction | Billed | Extract 1 `url` or 1-20 `urls` (NDJSON) into `json`, `markdown`, `text`, `links`, `semantic_tree`, or `xhr_json`. |
| `apiclay_client_apps_list` | Client Apps | Free | List Client Apps or inspect one `app_id` (routes, `web_origins`, SDK snippets, today's UTC usage, credits left). |
| `apiclay_client_app_create` | Client Apps | Free | Create a web, iOS, or Android Client App (`app_...`) scoped to exact vendor routes (up to 200 routes, 50 origins). |
| `apiclay_client_app_add` | Client Apps | Free | Add `https://` `web_origins` or vendor API routes to an existing Client App. |
| `apiclay_client_app_update` | Client Apps | Free | Remove origins or routes, pause or resume an app, or adjust `local_calls_per_hour` (0-10000) and `spend_alert_credits_per_day`. |
| `apiclay_client_app_call` | Client Apps | Billed | Test-call one allowed vendor route as a Client App under its allowlist and rate limits (no custom headers). |
| `apiclay_monitor_list` | Monitors | Free | List scheduled monitors on your account (up to 50) or inspect one `monitor_id`. |
| `apiclay_monitor_create` | Monitors | Billed / Mutating | Create a scheduled monitor (`300-604800s` interval or `once_at`) with webhook URL + signing secret (8-256 chars). |
| `apiclay_monitor_update` | Monitors | Mutating | Full update of a monitor's `name`, `target`, `schedule`, `diff`, `webhook`, `active`, or alert settings. |
| `apiclay_monitor_delete` | Monitors | Destructive | Permanently delete a scheduled monitor by `monitor_id`. |
| `apiclay_webset_create` | Websets | Billed per row | Run a batch enrichment (`route` or `extract`) over up to 10,000 rows (100 columns, 20 active websets, optional `max_cost_credits`). |
| `apiclay_webset_status` | Websets | Free | List the newest 100 websets or inspect progress, counts, and spend for one `webset_id`. |
| `apiclay_webset_results` | Websets | Free | Read paginated rows (`limit <= 500`) or export `jsonl` / `csv` results for a `webset_id`. |
| `apiclay_import_spec` | Publishing | Free (read-only) | Parse cURL, Postman, OpenAPI, HAR, or recorder content (`<= 2 MB`, ~1 MB MCP) into draft route definitions. |
| `apiclay_api_create` | Publishing | Mutating | Save (`is_active: false`) or publish (`is_active: true`) a `public` or `private` API listing (emails account owner). |

### Custom Slash Commands

- `/apiclay:discover <query>` runs free catalog search and schema comparison without billed or mutating calls.
- `/apiclay:extract <url> [format]` prepares single or batch `apiclay_extract_url` requests and waits for explicit approval.
- `/apiclay:client-app <web|ios|android> <name or app_id>` guides Client App creation, updates, smoke testing, and SDK integration.
- `/apiclay:automate <task>` guides scheduled monitors, batch websets, spec import, and API listing creation.

### Package Layout

```text
.
├── gemini-extension.json            # Gemini CLI extension manifest (httpUrl + keychain setting)
├── plugin.json                      # Antigravity plugin manifest
├── mcp_config.json                  # Antigravity MCP server and API key prompt
├── mcp.json                         # Portable Streamable HTTP MCP config
├── GEMINI.md                        # Context playbook covering all 18 ApiClay MCP tools
├── commands/apiclay/discover.toml   # /apiclay:discover custom slash command
├── commands/apiclay/extract.toml    # /apiclay:extract custom slash command
├── commands/apiclay/client-app.toml # /apiclay:client-app custom slash command
├── commands/apiclay/automate.toml   # /apiclay:automate custom slash command
├── skills/get-started/SKILL.md      # Buyer API key onboarding and workflow skill
├── skills/client-apps/SKILL.md      # Full Client Apps lifecycle and SDK snippets
├── skills/url-extract/SKILL.md      # Single and batch URL extraction reference
├── skills/monitors-websets/SKILL.md # Monitors, websets, spec import, and publishing
├── assets/icon.png                  # 512x512 ApiClay icon
├── LICENSE                          # MIT License
├── PRIVACY.md                       # Data handling disclosure
├── CHANGELOG.md                     # Release history
├── README.md                        # Documentation
└── tests/test_manifests.py          # Manifest, TOML command, playbook, and secret validation tests
```

## Security and Privacy

- **Keychain-backed credentials:** `gemini-extension.json` marks `APICLAY_API_KEY` as `sensitive: true` so Gemini CLI stores it in your OS keychain and restricts extension environment access strictly to declared `envVar` entries.
- **No inline trust override or command shell execution:** `gemini-extension.json` omits `trust` inside `mcpServers`, and all four TOML commands avoid inline shell execution.
- **Client App isolation:** `GEMINI.md` and `skills/client-apps/SKILL.md` prohibit embedding secret `apiclay_*` keys in frontend or mobile code and enforce vendor-API-only Client App routes.
- **Explicit approval on billed or mutating calls:** Gemini is instructed to disclose inputs, side effects, and published costs before running any billed or mutating tool, and to ask explicitly for `status` and `is_active` before calling `apiclay_api_create`.
- See [`PRIVACY.md`](PRIVACY.md) for data handling details and [`CHANGELOG.md`](CHANGELOG.md) for release notes.

## FAQ

**Why does `gemini-extension.json` use `httpUrl` while `mcp.json` uses `url`?**
Gemini CLI reserves `httpUrl` for Streamable HTTP MCP endpoints and `url` for legacy SSE endpoints. Antigravity and standard `mcp_config.json` files use `url` for Streamable HTTP. Both point to `https://api.apiclay.com/v1/mcp`.

**Does Gemini CLI use OAuth 2.1 or an API key with ApiClay?**
Gemini CLI authenticates with your personal `APICLAY_API_KEY` stored in your OS keychain via `gemini-extension.json`. ApiClay's OAuth 2.1 server separately supports ChatGPT, Cursor, Claude, Claude Code, VS Code, and other HTTPS Client ID Metadata Document clients.

**Can I add `apiclay/extract` to a browser Client App?**
No. Client Apps only allow vendor API routes; adding `apiclay/extract` returns `ROUTE_NOT_ALLOWED_IN_APPS`. Use `apiclay_extract_url` or backend code with your server-side API key instead.

**How do I extract up to 20 URLs in one request?**
Run `/apiclay:extract` or call `apiclay_extract_url` with `urls` (1-20), `format`, `render`, and a managed or BYO proxy. The gateway returns one NDJSON line per URL and refunds any URL that fails.

## Local Development and Testing

Run the manifest, TOML command, playbook, skill, and secret validation suite (Python 3 stdlib, no network required):

```sh
python3 -m unittest discover -s tests -v
```

## Resources and License

- [ApiClay Platform](https://apiclay.com)
- [Discover APIs](https://apiclay.com/discover)
- [Client Apps Guide](https://apiclay.com/docs/apiclay-client-apps.md)
- [API Keys Dashboard](https://apiclay.com/dashboard/keys)
- [LLM Documentation (`llms.txt`)](https://apiclay.com/llms.txt)
- [Privacy Policy](https://apiclay.com/privacy)
- [Terms of Service](https://apiclay.com/terms)
- [Contact and Support](https://apiclay.com/contact) (`hello@apiclay.com`)

Licensed under the [MIT License](LICENSE) by **ApiClay Team**.
