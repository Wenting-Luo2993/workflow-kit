import json
from pathlib import Path
import tempfile
import unittest

from validate import CATALOGS, validate


class ValidateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.entry = {
            "name": "sample",
            "version": "0.1.0",
            "description": "A sample workflow.",
            "source": "./plugins/sample",
        }
        self.catalog = {
            "name": "workflow-kit",
            "owner": {"name": "Example"},
            "plugins": [self.entry],
        }
        self.manifest = self.root / "plugins/sample/.claude-plugin/plugin.json"
        self.write_json(
            self.manifest,
            {key: self.entry[key] for key in ("name", "version", "description")},
        )
        self.skill = self.root / "plugins/sample/skills/triage/SKILL.md"
        self.skill.parent.mkdir(parents=True)
        self.skill.write_text(
            "---\nname: triage\ndescription: Inspect a PR.\n---\n\n# Triage\n\nRead only.\n",
            encoding="utf-8",
        )
        self.write_catalogs()

    def write_json(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")

    def write_catalogs(self):
        for name in CATALOGS:
            self.write_json(self.root / name, self.catalog)

    def test_valid_shared_plugin(self):
        self.assertEqual(validate(self.root), (1, 1))

    def test_catalog_drift(self):
        self.write_json(self.root / CATALOGS[1], {**self.catalog, "name": "other"})
        with self.assertRaisesRegex(ValueError, "identical"):
            validate(self.root)

    def test_missing_manifest_or_skill(self):
        for path in (self.manifest, self.skill):
            with self.subTest(path=path):
                original = path.read_text(encoding="utf-8")
                path.unlink()
                with self.assertRaises(OSError):
                    validate(self.root)
                path.write_text(original, encoding="utf-8")

    def test_unsafe_sources(self):
        for source in ("../sample", "/tmp/sample", "./plugins/../sample", "https://example.com"):
            with self.subTest(source=source):
                self.entry["source"] = source
                self.write_catalogs()
                with self.assertRaisesRegex(ValueError, "invalid local source"):
                    validate(self.root)

    def test_duplicate_and_unregistered_plugins(self):
        self.catalog["plugins"].append(self.entry.copy())
        self.write_catalogs()
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            validate(self.root)
        self.catalog["plugins"].pop()
        self.write_catalogs()
        (self.root / "plugins/unregistered").mkdir()
        with self.assertRaisesRegex(ValueError, "registrations differ"):
            validate(self.root)

    def test_manifest_mismatch(self):
        manifest = json.loads(self.manifest.read_text(encoding="utf-8"))
        manifest["version"] = "0.2.0"
        self.write_json(self.manifest, manifest)
        with self.assertRaisesRegex(ValueError, "metadata mismatch"):
            validate(self.root)

    def test_invalid_metadata(self):
        for field, value in (("name", "Bad Name"), ("version", "01.0.0"), ("description", "")):
            with self.subTest(field=field):
                original = self.entry[field]
                self.entry[field] = value
                self.write_catalogs()
                with self.assertRaises(ValueError):
                    validate(self.root)
                self.entry[field] = original

    def test_invalid_marketplace_metadata(self):
        for field, value in (("owner", None), ("plugins", []), ("name", "Bad Name")):
            with self.subTest(field=field):
                original = self.catalog[field]
                self.catalog[field] = value
                self.write_catalogs()
                with self.assertRaises(ValueError):
                    validate(self.root)
                self.catalog[field] = original

    def test_invalid_skills(self):
        cases = (
            "No frontmatter",
            "---\nname: triage\n",
            "---\nname: wrong\ndescription: Example.\n---\nInstructions.",
            "---\nname: triage\nname: triage\ndescription: Example.\n---\nInstructions.",
            "---\nname: triage\n---\nInstructions.",
            "---\nname: triage\ndescription: |\n---\nInstructions.",
            "---\nname: triage\ndescription: Example.\n---\n# Heading only\n",
        )
        for content in cases:
            with self.subTest(content=content):
                self.skill.write_text(content, encoding="utf-8")
                with self.assertRaises(ValueError):
                    validate(self.root)

    def test_empty_skills(self):
        self.skill.unlink()
        self.skill.parent.rmdir()
        with self.assertRaisesRegex(ValueError, "at least one skill"):
            validate(self.root)

    def test_linked_skill_resources(self):
        content = self.skill.read_text(encoding="utf-8")
        for target in ("missing.md", "../outside.md"):
            with self.subTest(target=target):
                self.skill.write_text(
                    content + f"\n[Resource]({target})\n", encoding="utf-8"
                )
                with self.assertRaises(ValueError):
                    validate(self.root)
        resource = self.skill.parent / "references" / "guide.md"
        resource.parent.mkdir()
        resource.write_text("# Guide\n", encoding="utf-8")
        self.skill.write_text(
            content + "\n[Guide](references/guide.md#section)\n"
            "[Docs](https://example.invalid/docs)\n",
            encoding="utf-8",
        )
        self.assertEqual(validate(self.root), (1, 1))


if __name__ == "__main__":
    unittest.main()
