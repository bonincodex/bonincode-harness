#!/usr/bin/env python3
"""Tests for tools/generate_adapters.py (zero-dependency unittest).

Run from the harness root:
  python3 -m unittest discover -s tools/tests -v

The expected file set is computed here independently from registry.json
(not by importing the generator's mapping), so a mapping bug on either
side shows up as a mismatch.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GENERATOR = ROOT / "tools" / "generate_adapters.py"

spec = importlib.util.spec_from_file_location("generate_adapters", GENERATOR)
gen = importlib.util.module_from_spec(spec)
sys.modules["generate_adapters"] = gen
spec.loader.exec_module(gen)

REGISTRY = json.loads((ROOT / "registry.json").read_text(encoding="utf-8"))
SINGULAR = {"skills": "skill", "agents": "agent", "patterns": "pattern", "templates": "template"}


def expected_files(registry: dict) -> dict[str, str]:
    """rel path -> source registry id, derived independently of the generator."""
    expected: dict[str, str] = {}
    for e in registry["skills"]:
        sid = f"skill:{e['name']}"
        expected[f".claude/commands/{e['name']}.md"] = sid
        expected[f".gemini/commands/{e['name']}.toml"] = sid
        expected[f".cursor/rules/skill-{e['name']}.mdc"] = sid
    for e in registry["patterns"]:
        sid = f"pattern:{e['name']}"
        expected[f".claude/commands/loop-{e['name']}.md"] = sid
        expected[f".gemini/commands/loop-{e['name']}.toml"] = sid
    for e in registry["templates"]:
        sid = f"template:{e['name']}"
        expected[f".claude/commands/template-{e['name'].lower()}.md"] = sid
        expected[f".gemini/commands/template-{e['name'].lower()}.toml"] = sid
    for e in registry["agents"]:
        expected[f".claude/agents/{e['name']}.md"] = f"agent:{e['name']}"
    for rel in (".claude/commands/bch.md", ".gemini/commands/bch.toml",
                ".cursor/rules/bch-overview.mdc", "AGENTS.md", ".claude-plugin/plugin.json"):
        expected[rel] = "registry:root"
    return expected


def make_stub_root(tmp: Path) -> Path:
    """Minimal harness tree: real registry.json + stub source files."""
    shutil.copy(ROOT / "registry.json", tmp / "registry.json")
    for section in SINGULAR:
        for entry in REGISTRY[section]:
            target = tmp / entry["path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(f"# {entry['name']} — stub title\n\nstub body\n", encoding="utf-8")
    return tmp


def snapshot(root: Path, rels) -> dict[str, tuple[str, int]]:
    snap = {}
    for rel in rels:
        data = (root / rel).read_bytes()
        snap[rel] = (hashlib.sha256(data).hexdigest(), (root / rel).stat().st_mtime_ns)
    return snap


class TestRealTree(unittest.TestCase):
    """The committed generated files must match registry.json exactly."""

    @classmethod
    def setUpClass(cls):
        cls.expected = expected_files(REGISTRY)

    def test_plan_matches_expected_bidirectional(self):
        plan = gen.build_plan(ROOT, gen.load_registry(ROOT))
        self.assertEqual(set(plan), set(self.expected),
                         "generator plan != independently derived expected set")

    def test_on_disk_no_missing_no_extra(self):
        for rel_dir, suffix in gen.GENERATED_DIRS.items():
            on_disk = {f"{rel_dir}/{p.name}" for p in (ROOT / rel_dir).iterdir()
                       if p.is_file() and p.suffix == suffix}
            want = {r for r in self.expected if r.startswith(rel_dir + "/")}
            self.assertEqual(on_disk, want, f"{rel_dir}: extra/missing files")
        for rel in gen.GENERATED_FILES:
            self.assertTrue((ROOT / rel).is_file(), f"missing {rel}")

    def test_check_mode_passes_on_real_tree(self):
        self.assertEqual(gen.main(["--root", str(ROOT), "--check"]), 0)

    def test_every_file_marked_with_source_id(self):
        for rel, sid in self.expected.items():
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn(gen.DO_NOT_EDIT, text, rel)
            self.assertIn(gen.MARKER, text, rel)
            self.assertIn(f"Source: {sid}", text, rel)

    def test_agents_md_lists_every_registry_entry(self):
        text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        for section, singular in SINGULAR.items():
            for entry in REGISTRY[section]:
                self.assertIn(f"{singular}:{entry['name']}", text)
                self.assertIn(entry["path"], text)

    def test_plugin_json_valid_and_matches_registry(self):
        manifest = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], REGISTRY["name"])
        self.assertEqual(manifest["version"], REGISTRY["version"])
        for key in ("commands", "agents", "skills"):
            self.assertTrue((ROOT / manifest[key]).is_dir(), f"plugin {key} path missing")

    def test_gemini_toml_parses(self):
        for rel in self.expected:
            if rel.endswith(".toml"):
                data = tomllib.loads((ROOT / rel).read_text(encoding="utf-8"))
                self.assertTrue(data["description"], rel)
                self.assertIn("{{args}}", data["prompt"], rel)

    def test_claude_and_cursor_frontmatter(self):
        for rel in self.expected:
            if rel.startswith((".claude/", ".cursor/")):
                text = (ROOT / rel).read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\n"), rel)
                frontmatter = text.split("---\n", 2)[1]
                self.assertIn("description:", frontmatter, rel)
        overview = (ROOT / ".cursor/rules/bch-overview.mdc").read_text(encoding="utf-8")
        self.assertIn("alwaysApply: true", overview)
        for rel in self.expected:
            if rel.startswith(".cursor/rules/skill-"):
                self.assertIn("alwaysApply: false", (ROOT / rel).read_text(encoding="utf-8"), rel)

    def test_registry_adapters_section_matches_reality(self):
        adapters = REGISTRY.get("adapters")
        self.assertIsInstance(adapters, dict, "registry.json must register the adapter layer")
        self.assertEqual(adapters["generator"], "tools/generate_adapters.py")
        self.assertTrue((ROOT / adapters["generator"]).is_file())
        targets = set(adapters["generatedTargets"])
        actual = set(gen.GENERATED_DIRS) | set(gen.GENERATED_FILES)
        self.assertEqual(targets, actual)
        for target in targets:
            self.assertTrue((ROOT / target).exists(), f"registered target missing: {target}")


class TestGeneratorBehavior(unittest.TestCase):
    """Idempotence, stale/foreign handling, and validation on a stub tree."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bch-adapters-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        make_stub_root(self.tmp)
        self.registry = gen.load_registry(self.tmp)
        self.plan = gen.build_plan(self.tmp, self.registry)

    def test_generate_then_idempotent(self):
        diff = gen.apply_plan(self.tmp, self.plan)
        self.assertEqual(len(diff["missing"]), len(self.plan))
        before = snapshot(self.tmp, self.plan)
        diff2 = gen.apply_plan(self.tmp, gen.build_plan(self.tmp, self.registry))
        self.assertEqual(diff2, {"missing": [], "changed": [], "stale": []})
        self.assertEqual(snapshot(self.tmp, self.plan), before,
                         "second run must not rewrite any file (content or mtime)")

    def test_check_detects_tamper_and_missing(self):
        gen.apply_plan(self.tmp, self.plan)
        self.assertEqual(gen.main(["--root", str(self.tmp), "--check"]), 0)
        victim = self.tmp / "AGENTS.md"
        victim.write_text(victim.read_text(encoding="utf-8") + "\nhand edit\n", encoding="utf-8")
        self.assertEqual(gen.main(["--root", str(self.tmp), "--check"]), 1)
        gen.apply_plan(self.tmp, self.plan)  # regenerate repairs the tamper
        self.assertEqual(gen.main(["--root", str(self.tmp), "--check"]), 0)
        (self.tmp / ".claude/commands/bch.md").unlink()
        self.assertEqual(gen.main(["--root", str(self.tmp), "--check"]), 1)

    def test_stale_generated_file_removed_foreign_file_protected(self):
        gen.apply_plan(self.tmp, self.plan)
        stale = self.tmp / ".claude/commands/old-skill.md"
        stale.write_text(f"<!-- {gen.MARKER} — {gen.DO_NOT_EDIT}. Source: skill:old -->\n",
                         encoding="utf-8")
        diff = gen.apply_plan(self.tmp, self.plan)
        self.assertEqual(diff["stale"], [".claude/commands/old-skill.md"])
        self.assertFalse(stale.exists())

        foreign = self.tmp / ".cursor/rules/my-own-rule.mdc"
        foreign.write_text("hand-written, not generated\n", encoding="utf-8")
        with self.assertRaises(gen.AdapterError):
            gen.apply_plan(self.tmp, self.plan)
        self.assertTrue(foreign.exists(), "foreign file must never be deleted")

    def test_writes_only_generated_locations(self):
        gen.apply_plan(self.tmp, self.plan)
        written = {str(p.relative_to(self.tmp)) for p in self.tmp.rglob("*") if p.is_file()}
        sources = {e["path"] for s in SINGULAR for e in REGISTRY[s]} | {"registry.json"}
        self.assertEqual(written - sources, set(self.plan))

    def test_invalid_registry_rejected(self):
        bad = json.loads(json.dumps(REGISTRY))
        bad["skills"][0]["name"] = "../evil"
        with self.assertRaises(gen.AdapterError):
            gen.validate_registry(self.tmp, bad)
        bad2 = json.loads(json.dumps(REGISTRY))
        bad2["agents"].append(dict(bad2["agents"][0]))  # duplicate name
        with self.assertRaises(gen.AdapterError):
            gen.validate_registry(self.tmp, bad2)
        bad3 = json.loads(json.dumps(REGISTRY))
        bad3["patterns"][0]["path"] = "patterns/does-not-exist.md"
        with self.assertRaises(gen.AdapterError):
            gen.validate_registry(self.tmp, bad3)


if __name__ == "__main__":
    unittest.main()
