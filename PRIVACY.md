# Privacy Policy for ApiClay Gemini CLI and Antigravity Extension

Published by **ApiClay Team** (`hello@apiclay.com`). This extension connects Gemini CLI and Antigravity to ApiClay's hosted POST-only, stateless Streamable HTTP MCP server at `https://api.apiclay.com/v1/mcp`.

## Authentication and Credentials

- **API-key authentication for Gemini CLI and Antigravity:** This extension authenticates strictly with your personal ApiClay buyer API key (`APICLAY_API_KEY`, stored in your operating system keychain via `gemini-extension.json` `settings[].sensitive = true`), sent only over HTTPS in the `Authorization: Bearer` header to `https://api.apiclay.com/v1/mcp`.
- **OAuth 2.1 availability on other clients:** ApiClay's hosted OAuth 2.1 server (`https://apiclay.com/.well-known/oauth-authorization-server`) supports ChatGPT, Cursor (`apiclay-cursor`), Claude, Claude Code, VS Code, and other HTTPS Client ID Metadata Document clients; Gemini CLI uses `APICLAY_API_KEY` from your keychain.

## Data Sent and Upstream API Forwarding

- **Read-only discovery, status, and spec parsing:** Catalog searches (`apiclay_search_apis`), vendor lookups (`apiclay_describe_api`), Client App configuration (`apiclay_client_apps_list`, `apiclay_client_app_create`, `apiclay_client_app_add`, `apiclay_client_app_update`), monitor listing (`apiclay_monitor_list`), webset status and result reads (`apiclay_webset_status`, `apiclay_webset_results`), and read-only spec parsing (`apiclay_import_spec`) are processed by ApiClay without contacting third-party API providers.
- **Upstream API providers and buyer-supplied proxies:** When you approve `apiclay_call_api`, `apiclay_extract_url`, `apiclay_client_app_call`, or a batch run via `apiclay_webset_create`, ApiClay forwards only the route's declared public query, body, allowed headers (including optional `X-ApiClay-Async: true` for background runs), or target URLs to the selected upstream provider or public website. Credentials, cookies, and framing headers passed in tool arguments are dropped by the gateway. If you supply your own proxy (`hostname`, `username`, `password`), ApiClay uses it only for that call, never adds it to your account's saved proxies, and may keep it encrypted inside a background run record only until ApiClay deletes that run record.
- **Monitors and API listing creation:** Approved `apiclay_monitor_create` and `apiclay_monitor_update` calls store your target, schedule, and webhook URL + signing secret to deliver change notifications. Approved `apiclay_api_create` calls save or publish an API listing under your account and email the account owner.
- **Browser and mobile Client Apps:** Apps built with ApiClay Client Apps carry only a public `app_...` App ID locked to approved vendor API routes (`apiclay/extract` cannot be added to Client Apps), HTTPS origins, and rate limits, never your secret `apiclay_*` API key.

## What This Extension Does Not Do

- It does not declare any shell execution (`!{...}`) inside its custom TOML slash commands.
- It does not read unrelated environment variables outside `APICLAY_API_KEY` declared in `gemini-extension.json`.
- It does not send telemetry to third-party analytics services.

## Policies and Contact

- Full ApiClay Privacy Policy: https://apiclay.com/privacy
- Terms of Service: https://apiclay.com/terms
- Privacy and Support Email: hello@apiclay.com
- Contact Page: https://apiclay.com/contact
