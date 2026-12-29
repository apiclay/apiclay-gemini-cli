# Changelog

All notable changes to the ApiClay extension for Gemini CLI and Antigravity are documented in this file.

## [1.0.0] - 2026-12-28

### Added
- Gemini CLI extension manifest (`gemini-extension.json`) with Streamable HTTP `httpUrl` (POST-only and stateless), sensitive OS keychain `APICLAY_API_KEY` setting, and automatic `GEMINI.md` context loading.
- Portable Streamable HTTP `mcp.json` for Antigravity and standard MCP clients.
- Four custom Gemini CLI TOML slash commands (`commands/apiclay/discover.toml`, `commands/apiclay/extract.toml`, `commands/apiclay/client-app.toml`, `commands/apiclay/automate.toml`) covering all 18 ApiClay MCP tools with zero inline shell execution.
- Four on-demand skills (`skills/get-started`, `skills/client-apps`, `skills/url-extract`, `skills/monitors-websets`) covering `X-ApiClay-Async: true`, `apiclay_extract_url`, Client Apps (`apiclay/extract` disallowed), scheduled monitors, batch websets, spec import, and API publishing (`status` + `is_active`).
- MIT `LICENSE`, `PRIVACY.md`, 512x512 icon asset, and local Python validation tests (including stdlib `tomllib` command validation).
