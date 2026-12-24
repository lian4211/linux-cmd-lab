#!/usr/bin/env python3
"""Tests for the original linux-cmd-lab skill structure, lookup CLI, and sanitization."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import linux_lookup  # noqa: E402


class OriginalSkillTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index = linux_lookup.load()

    def run_cli(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "linux_lookup.py"), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def test_index_matches_manual(self) -> None:
        expected = linux_lookup.parse_markdown(linux_lookup.REF_MD.read_text(encoding="utf-8"))
        self.assertEqual(self.index["commands"], expected["commands"])
        self.assertEqual(self.index["scenarios"], expected["scenarios"])
        self.assertEqual(self.index["source"], "references/linux_commands_agent.md")

    def test_expected_counts(self) -> None:
        self.assertEqual(len(self.index["commands"]), 55)
        self.assertEqual(len(self.index["scenarios"]), 53)
        for cmd in ("mkdir", "chmod", "grep", "tar", "find", "hostname"):
            self.assertIn(cmd, self.index["commands"])

    def test_cli_find_pages_and_list(self) -> None:
        result = self.run_cli("find", "tar")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("tar", result.stdout)
        self.assertIn("选项", result.stdout)

        result = self.run_cli("find", "tar", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["commands"][0]["key"], "tar")

        result = self.run_cli("pages", "60-62")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("tail", result.stdout)

        result = self.run_cli("list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertGreaterEqual(len(result.stdout.strip().splitlines()), 55)

    def test_build_to_temp_index(self) -> None:
        original_target = linux_lookup.INDEX_JSON
        try:
            with tempfile.TemporaryDirectory() as tmp:
                target = Path(tmp) / "index.json"
                linux_lookup.INDEX_JSON = target
                built = linux_lookup.build()
                loaded = json.loads(target.read_text(encoding="utf-8"))
                self.assertEqual(loaded["commands"], built["commands"])
                self.assertEqual(len(loaded["commands"]), 55)
        finally:
            linux_lookup.INDEX_JSON = original_target

    def test_structure_and_sanitization(self) -> None:
        skill_md = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for relative in (
            "references/linux_commands_agent.md",
            "references/centos7_runbook.md",
            "references/execution_report_sample.md",
            "scripts/linux_lookup.py",
            "scripts/linux_commands_index.json",
        ):
            self.assertTrue((ROOT / relative).is_file(), relative)
            self.assertIn(relative, skill_md)

        # Previous mistaken repository layout must be gone.
        for stale in ("scripts/query_commands.py", "scripts/build_index.py", "references/command-manual.md"):
            self.assertFalse((ROOT / stale).exists(), stale)

        report = (ROOT / "references" / "execution_report_sample.md").read_text(encoding="utf-8")
        runbook = (ROOT / "references" / "centos7_runbook.md").read_text(encoding="utf-8")
        self.assertIn("最小信息记录", skill_md)
        for forbidden in ("执行通道",):
            self.assertNotIn(forbidden, report + runbook + skill_md)
        self.assertNotRegex(report + runbook, r"[A-Za-z]:\\Users\\")

        public_ips = []
        for ip in re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", report + runbook):
            parts = [int(x) for x in ip.split(".")]
            is_private = parts[0] == 10 or (parts[0] == 172 and 16 <= parts[1] <= 31) or (parts[0] == 192 and parts[1] == 168)
            if not is_private and parts[0] < 224:
                public_ips.append(ip)
        self.assertEqual(public_ips, [])


if __name__ == "__main__":
    unittest.main()
