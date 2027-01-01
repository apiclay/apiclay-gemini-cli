---
name: monitors-websets
description: Schedule webhook monitors, run batch webset enrichments up to 10,000 rows, import OpenAPI/Postman/cURL/HAR specs, and save or publish ApiClay API listings via MCP.
license: MIT
metadata:
  author: ApiClay Team
  version: "1.0.0"
---

# Monitors, Websets, Spec Import, and API Publishing

ApiClay exposes 9 MCP tools for scheduled monitoring, batch data enrichments, read-only spec parsing, and API publishing (management rate limit: 240 calls/min per account; 60/min for `apiclay_import_spec`; 30/min for `apiclay_webset_create`).

## 1. Scheduled Monitors (Up to 50 per Account)

- **`apiclay_monitor_list` (Free):** Omit `monitor_id` to list all monitors, or pass `monitor_id` to inspect one.
- **`apiclay_monitor_create` (Billed / Mutating -- approval required):** Required: `name`, `target`, `schedule` (`300-604800s` interval or `once_at`), `webhook` (`{url, secret}` with secret 8-256 chars; 3 delivery attempts; never ask users to paste webhook secrets into chat). Optional: `diff`, `active`. If the user has no webhook secret, create a random one (32 or more characters), show it once, and tell them to save it in the private settings of the app that receives the webhook (for example an environment variable, never in code), where it checks the `X-ApiClay-Signature-256` header.
- **`apiclay_monitor_update` (Mutating -- full update, approval required):** Required: `monitor_id`, `name`, `target`, `schedule`. Optional: `diff`, `webhook` (omit `secret` to keep existing), `active`, `trigger_route`, `alert_on_failure`, `save_run_history`. Always read via `apiclay_monitor_list(monitor_id)` first, copy only those mutable fields, and strip read-only fields (`state`, `created_at`, `updated_at`, `automation_id`, `webhook.secret_set`) because `apiclay_monitor_update` rejects unknown properties (`additionalProperties: false`).
- **`apiclay_monitor_delete` (Destructive -- approval required):** Required: `monitor_id`.
- **REST-only companion endpoints:** `POST /v1/monitors/<id>/run` and `GET /v1/monitors/<id>/deliveries`.

## 2. Batch Websets (Up to 10,000 Rows, 100 Columns, 20 Active)

- **`apiclay_webset_create` (Billed per row -- approval required):** Required: `name`, `rows` (~1 MB MCP body; use REST `POST /v1/websets` for up to 6 MB / CSV). Optional: `kind` (`route` or `extract`), `target`, `mapping` (1-50), `extract` (requires `proxy`: `{hostname, username, password}` or `{visibility: "apiclay", type, country, cap_bytes}`), `concurrency` (1-50, default 8), `max_cost_credits`.
- **`apiclay_webset_status` (Free):** Omit `webset_id` to list the newest 100 websets, or pass `webset_id` for status (terminal status is `"done"`, not `"completed"`), nested row `counts` (`{total, done, ok, failed, skipped}`), spend, and Unix-second `*_at` timestamps.
- **`apiclay_webset_results` (Free):** Required: `webset_id`. Optional: `offset`, `limit` (<= 500, default 50), `export` (`jsonl` or `csv`).
- **REST-only companion endpoints:** `POST /v1/websets/<id>/pause`, `POST /v1/websets/<id>/resume` (accepts optional `{"max_cost_credits": ...}` body to raise or update the spend cap), `POST /v1/websets/<id>/cancel`, and `DELETE /v1/websets/<id>`.

## 3. Spec Import and API Listing Creation

- **`apiclay_import_spec` (Free, read-only):** Required: `content` (<= 2 MB REST, ~1 MB MCP body). Optional: `kind` (`auto`, `curl`, `postman`, `openapi`, `har`, `recorder`; `live_url` refused).
- **`apiclay_api_create` (Mutating, emails account owner -- explicit confirmation required):**
  - **Always ask the user explicitly** for `status` (`"public"` vs `"private"`) and `is_active` (`true` Publish vs `false` Save draft) before calling.
  - Required: `name`, `short_title`, `version`, `about`, `category`, `tags`, `pay_as_you_go_price`, `status`, `is_active`, plus `datasource_type` (for example `"custom_http_api"` or `"swagger"`, required by the API endpoint; note the response does not echo `status` or `is_active`).
  - Optional: `datasource_type`, `datasource_value`, `custom_http_routes` (1-100 routes; each requires `proxy`, row `visibility`, and `type`; strip secrets from `name` and `playground_path`), `datasource_tables`, `datasource_airtable_token`, `trial_enabled`, `trial_requests`, `rate_limits`, `plans`, `active_plan_index`.
