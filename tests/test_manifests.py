"""Validation tests for the ApiClay Gemini CLI extension manifests, TOML commands, GEMINI.md, skills, docs, and icon."""

from __future__ import annotations

import json
from pathlib import Path
import re
import tomllib
import unittest


PLUGIN_ROOT = Path(__file__).resolve().parent.parent
CANONICAL_ICON = PLUGIN_ROOT.parent / "apiclay" / "assets" / "icon.png"

EXPECTED_MCP_URL = "https://api.apiclay.com/v1/mcp"
EXPECTED_TOOLS = [
    "apiclay_search_apis",
    "apiclay_describe_api",
    "apiclay_call_api",
    "apiclay_extract_url",
    "apiclay_client_apps_list",
    "apiclay_client_app_create",
    "apiclay_client_app_add",
    "apiclay_client_app_update",
    "apiclay_client_app_call",
    "apiclay_monitor_list",
    "apiclay_monitor_create",
    "apiclay_monitor_update",
    "apiclay_monitor_delete",
    "apiclay_webset_create",
    "apiclay_webset_status",
    "apiclay_webset_results",
    "apiclay_import_spec",
    "apiclay_api_create",
]
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")
KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SECRET_RE = re.compile(r"\bapiclay_[A-Za-z0-9_-]{12,}\b")
BEARER_LITERAL_RE = re.compile(r"Bearer\s+(?!\$\{|<)[A-Za-z0-9._-]{16,}")
ALLOWED_APICLAY_IDENTIFIERS = set(EXPECTED_TOOLS)


def parse_frontmatter(path: Path) -> tuple[dict[str, str], str]:
    text = path.read_text("utf-8")
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        raise AssertionError(f"{path} must start with YAML frontmatter '---'")
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise AssertionError(f"{path} frontmatter missing closing '---'")

    meta: dict[str, str] = {}
    for line in lines[1:end_idx]:
        if not line.strip() or line.startswith(" ") or line.startswith("\t"):
            continue
        if ":" in line:
            key, val = line.split(":", 1)
            meta[key.strip()] = val.strip().strip('"').strip("'")
    body = "\n".join(lines[end_idx + 1 :])
    return meta, body


class GeminiCliManifestTests(unittest.TestCase):
    def test_gemini_extension_json_schema(self):
        ext_path = PLUGIN_ROOT / "gemini-extension.json"
        data = json.loads(ext_path.read_text("utf-8"))

        self.assertRegex(data["name"], KEBAB_RE)
        self.assertRegex(data["version"], SEMVER_RE)
        self.assertTrue(data["description"].strip())
        self.assertEqual(data["author"]["name"], "ApiClay Team")
        self.assertEqual(data["author"]["email"], "hello@apiclay.com")
        self.assertEqual(data["contextFileName"], "GEMINI.md")
        self.assertTrue((PLUGIN_ROOT / data["contextFileName"]).is_file())

        server = data["mcpServers"]["apiclay"]
        self.assertEqual(server["httpUrl"], EXPECTED_MCP_URL)
        self.assertEqual(
            server["headers"]["Authorization"],
            "Bearer ${APICLAY_API_KEY}",
        )
        self.assertGreaterEqual(server.get("timeout", 0), 120000)
        self.assertNotIn("trust", server, "Extension manifests must not set inline trust")

        settings = data["settings"]
        self.assertIsInstance(settings, list)
        self.assertEqual(len(settings), 1)
        self.assertEqual(settings[0]["envVar"], "APICLAY_API_KEY")
        self.assertTrue(settings[0]["sensitive"])

    def test_required_docs_exist(self):
        for rel in (".gitignore", "LICENSE", "PRIVACY.md", "CHANGELOG.md", "README.md"):
            p = PLUGIN_ROOT / rel
            self.assertTrue(p.is_file(), f"Missing required doc {rel}")
            self.assertTrue(p.read_text("utf-8").strip())
        self.assertIn("MIT License", (PLUGIN_ROOT / "LICENSE").read_text("utf-8"))
        privacy = (PLUGIN_ROOT / "PRIVACY.md").read_text("utf-8")
        self.assertIn("hello@apiclay.com", privacy)
        self.assertIn("APICLAY_API_KEY", privacy)

    def test_mcp_json_schema(self):
        mcp_path = PLUGIN_ROOT / "mcp.json"
        data = json.loads(mcp_path.read_text("utf-8"))

        server = data["mcpServers"]["apiclay"]
        self.assertEqual(server["type"], "http")
        self.assertEqual(server["url"], EXPECTED_MCP_URL)
        self.assertEqual(
            server["headers"]["Authorization"],
            "Bearer ${APICLAY_API_KEY}",
        )

    def test_antigravity_plugin_files(self):
        plugin = json.loads((PLUGIN_ROOT / "plugin.json").read_text("utf-8"))
        extension = json.loads((PLUGIN_ROOT / "gemini-extension.json").read_text("utf-8"))
        self.assertEqual(plugin["$schema"], "https://antigravity.google/schemas/v1/plugin.json")
        self.assertRegex(plugin["name"], KEBAB_RE)
        self.assertEqual(plugin["version"], extension["version"])
        self.assertTrue((PLUGIN_ROOT / plugin["logo"]).is_file())
        self.assertLessEqual(len(plugin["suggestedPrompts"]), 3)

        config = json.loads((PLUGIN_ROOT / "mcp_config.json").read_text("utf-8"))
        server = config["mcpServers"]["apiclay"]
        self.assertEqual(server["serverUrl"], EXPECTED_MCP_URL)
        self.assertEqual(server["headers"]["Authorization"], "Bearer ${APICLAY_API_KEY}")
        self.assertEqual([v["name"] for v in server["variables"]], ["APICLAY_API_KEY"])

    def test_toml_slash_commands_valid_and_safe(self):
        commands_dir = PLUGIN_ROOT / "commands" / "apiclay"
        expected_cmds = ("discover.toml", "extract.toml", "client-app.toml", "automate.toml")
        combined_prompts = ""
        for cmd_name in expected_cmds:
            cmd_path = commands_dir / cmd_name
            self.assertTrue(cmd_path.is_file(), f"Missing TOML command {cmd_path}")
            parsed = tomllib.loads(cmd_path.read_text("utf-8"))
            self.assertTrue(parsed.get("description", "").strip())
            prompt = parsed.get("prompt", "")
            self.assertTrue(prompt.strip())
            self.assertIn("{{args}}", prompt)
            self.assertNotIn(
                "!{",
                prompt,
                f"Command {cmd_name} must not execute arbitrary inline shell commands",
            )
            combined_prompts += "\n" + prompt

        for tool_name in EXPECTED_TOOLS:
            self.assertIn(tool_name, combined_prompts, f"Commands missing {tool_name}")

    def test_gemini_md_documents_all_18_tools_and_safety(self):
        md_text = (PLUGIN_ROOT / "GEMINI.md").read_text("utf-8")
        self.assertIn(EXPECTED_MCP_URL, md_text)
        self.assertIn("https://apiclay.com/dashboard/keys", md_text)
        self.assertIn("https://apiclay.com/docs/apiclay-client-apps.md", md_text)
        self.assertIn("'use client'", md_text)
        self.assertIn("X-ApiClay-Async", md_text)
        self.assertIn("ROUTE_NOT_ALLOWED_IN_APPS", md_text)
        self.assertIn("is_active", md_text)
        for tool_name in EXPECTED_TOOLS:
            self.assertIn(tool_name, md_text, f"GEMINI.md missing {tool_name}")

    def test_all_skills_frontmatter_and_tool_coverage(self):
        combined = ""
        for skill_name in ("get-started", "client-apps", "url-extract", "monitors-websets"):
            skill_path = PLUGIN_ROOT / "skills" / skill_name / "SKILL.md"
            self.assertTrue(skill_path.is_file())
            meta, body = parse_frontmatter(skill_path)
            self.assertEqual(meta.get("name"), skill_name)
            self.assertTrue(meta.get("description"))
            self.assertLessEqual(len(meta["description"]), 1024)
            combined += "\n" + body

        self.assertIn(EXPECTED_MCP_URL, combined)
        self.assertIn("X-ApiClay-Async", combined)
        self.assertIn("ROUTE_NOT_ALLOWED_IN_APPS", combined)
        for tool_name in EXPECTED_TOOLS:
            self.assertIn(tool_name, combined, f"Skills missing {tool_name}")

    def test_icon_matches_canonical_png(self):
        icon_path = PLUGIN_ROOT / "assets" / "icon.png"
        icon_bytes = icon_path.read_bytes()
        self.assertTrue(icon_bytes.startswith(b"\x89PNG\r\n\x1a\n"))
        if CANONICAL_ICON.is_file():
            self.assertEqual(icon_bytes, CANONICAL_ICON.read_bytes())

    def test_no_hardcoded_secrets(self):
        for path in PLUGIN_ROOT.rglob("*"):
            if (
                not path.is_file()
                or path.suffix == ".png"
                or any(part in {".git", "__pycache__", "node_modules"} for part in path.parts)
            ):
                continue
            text = path.read_text("utf-8")
            suspicious = [
                m.group(0)
                for m in SECRET_RE.finditer(text)
                if m.group(0) not in ALLOWED_APICLAY_IDENTIFIERS
            ]
            self.assertEqual(
                suspicious,
                [],
                f"Potential hardcoded ApiClay API key found in {path}: {suspicious}",
            )
            self.assertIsNone(
                BEARER_LITERAL_RE.search(text),
                f"Hardcoded Bearer token found in {path}",
            )


if __name__ == "__main__":
    unittest.main()
