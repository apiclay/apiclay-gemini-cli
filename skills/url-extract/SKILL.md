---
name: url-extract
description: Extract Markdown, structured JSON, text, links, semantic trees, or intercepted XHR JSON from 1 to 20 public URLs using apiclay_extract_url or advanced apiclay_call_api options.
license: MIT
metadata:
  author: ApiClay Team
  version: "1.0.0"
---

# ApiClay URL Extraction (`apiclay_extract_url`)

Prefer the dedicated **`apiclay_extract_url`** MCP tool to fetch and convert public web pages into Markdown, JSON, text, links, semantic trees, or intercepted XHR JSON. Note that `apiclay/extract` cannot be added to a Client App (`ROUTE_NOT_ALLOWED_IN_APPS`) and does not accept `X-ApiClay-Async: true`.

## Approval and Cost Disclosure

URL extraction is billed per extracted URL (`X-ApiClay-Extract-Cost`) plus browser rendering fees (`X-ApiClay-Browser-Fee`) and ApiClay proxy data fees (`X-ApiClay-Proxy-Fee`). Failed URLs are refunded automatically. Disclose target URL(s), `format` / `render`, proxy config, and applicable fees and wait for explicit user approval before invoking `apiclay_extract_url` or `apiclay_call_api`.

## Dedicated Tool: `apiclay_extract_url` (Recommended)

Send **`url`** (single page) OR **`urls`** (1-20 URLs returning one NDJSON line per URL) -- never both.
- **Required proxy (choose one):**
  - Managed proxy: `proxy_type` (e.g. `"residential"`), `country` (e.g. `"US"`), `cap_bytes` (e.g. `2000000`)
  - Buyer's own proxy: `hostname` (`"host:port"`), `username`, `password` (never ask users to paste proxy passwords into chat or commit credentials; prefer an ApiClay managed proxy unless the user explicitly provides their own via env or secret store)
- **Optional fields:** `format` (`json`, `markdown`, `text`, `links`, `semantic_tree`, `xhr_json`), `render` (`static`, `js`, `auto`), `selector` (CSS selector, <= 256 bytes).
- For slow or multi-page extractions (since `apiclay/extract` does not accept `X-ApiClay-Async: true`), prefer `apiclay_webset_create` (`kind: "extract"`). For slow vendor routes on `apiclay_call_api`, pass header `X-ApiClay-Async: true` and poll (`GET`), cancel (`DELETE`), or approve Stage 2 (`POST .../approve`) at `/v1/api/apiclay/runs/<run_id>` (`vendor: "apiclay"`, `path: "runs/<run_id>"`).

## Advanced Options via `apiclay_call_api` (`vendor: "apiclay"`, `path: "extract"`)

Use `apiclay_call_api` only when you need `page_json`, `browser_engine`, `wait_until`, `eval_js`, `intercept_url`, or custom `extract` rules:
- **`GET`:** `query: {"url": "https://example.com"}`, mandatory `X-Proxy-Config` header (`{"apiclay":"residential","country":"US","cap_bytes":2000000}` or buyer proxy), optional headers `X-ApiClay-Html`, `X-ApiClay-Render`, `X-ApiClay-Browser`, `X-ApiClay-Wait-Until`, `X-ApiClay-Html-Selector`, `X-ApiClay-Eval`, `X-ApiClay-Intercept-Url`, `X-ApiClay-Extract`.
- **`POST`:** `body: {"urls": [... up to 20 ...], "output_mode": "markdown", "render_mode": "auto", "html_selector": "main", "proxy": {"apiclay": "residential", "country": "US", "cap_bytes": 2000000}}` (plus optional `browser_engine`, `wait_until`, `eval_js`, `intercept_url`, `extract`). Returns one NDJSON line per URL.
