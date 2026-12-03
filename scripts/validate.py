"""Validate workflow-kit's intentionally small, shared marketplace format."""

import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
CATALOGS = (".github/plugin/marketplace.json", ".claude-plugin/marketplace.json")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value, label, limit=1024):
    require(
        isinstance(value, str) and bool(value.strip()) and len(value) <= limit,
        f"{label}: expected nonempty text of at most {limit} characters",
    )


def slug(value, label):
    text(value, label, 64)
    require(SLUG.fullmatch(value) is not None, f"{label}: expected lowercase kebab-case")


def read_json(path):
    value = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(value, dict), f"{path}: expected a JSON object")
    return value


def inside(path, parent):
    require(
        path.resolve().is_relative_to(parent.resolve()),
        f"{path}: path escapes {parent}",
    )


def metadata(value, label):
    slug(value.get("name"), f"{label} name")
    text(value.get("version"), f"{label} version")
    require(
        VERSION.fullmatch(value["version"]) is not None,
        f"{label}: expected an X.Y.Z version without leading zeros",
    )
    text(value.get("description"), f"{label} description")


def validate_skill(path):
    content = path.read_text(encoding="utf-8")
    lines = content.splitlines()
    require(lines and lines[0] == "---", f"{path}: missing frontmatter")
    try:
        end = lines.index("---", 1)
    except ValueError as error:
        raise ValueError(f"{path}: unclosed frontmatter") from error
    fields = {}
    for line in lines[1:end]:
        key, separator, value = line.partition(": ")
        require(
            separator and key in {"name", "description"} and key not in fields,
            f"{path}: expected unique name and description fields",
        )
        require(
            value == value.strip()
            and bool(value)
            and value[0] not in "'\"!&*{}[]|>@`%#"
            and ": " not in value
            and " #" not in value,
            f"{path}: frontmatter values must be single-line plain scalars",
        )
        fields[key] = value
    require(set(fields) == {"name", "description"}, f"{path}: incomplete frontmatter")
    slug(fields["name"], f"{path} name")
    require(fields["name"] == path.parent.name, f"{path}: skill name mismatch")
    text(fields["description"], f"{path} description")
    require(
        any(line.strip() and not line.startswith("#") for line in lines[end + 1 :]),
        f"{path}: missing skill instructions",
    )
    for target in re.findall(r"\[[^\]]+\]\(([^)\s]+)\)", content):
        if "://" in target or target.startswith("#"):
            continue
        resource = path.parent / target.split("#", 1)[0]
        inside(resource, path.parent)
        require(resource.is_file(), f"{path}: missing linked resource {target}")


def validate(root=ROOT):
    root = Path(root).resolve()
    catalogs = [read_json(root / name) for name in CATALOGS]
    require(catalogs[0] == catalogs[1], "Marketplace catalogs must be identical")
    catalog = catalogs[0]
    slug(catalog.get("name"), "marketplace name")
    owner = catalog.get("owner")
    require(isinstance(owner, dict), "marketplace owner must be an object")
    text(owner.get("name"), "marketplace owner name")
    plugins = catalog.get("plugins")
    require(isinstance(plugins, list) and bool(plugins), "plugins must be a nonempty array")
    inside(root / "plugins", root)
    registered = set()
    skill_count = 0
    for entry in plugins:
        require(isinstance(entry, dict), "plugin entries must be objects")
        metadata(entry, "catalog plugin")
        name = entry["name"]
        require(name not in registered, f"Duplicate plugin: {name}")
        registered.add(name)
        require(entry.get("source") == f"./plugins/{name}", f"{name}: invalid local source")
        plugin = root / "plugins" / name
        inside(plugin, root / "plugins")
        manifest_path = plugin / ".claude-plugin" / "plugin.json"
        inside(manifest_path, plugin)
        manifest = read_json(manifest_path)
        metadata(manifest, str(manifest_path))
        require(
            all(manifest[key] == entry[key] for key in ("name", "version", "description")),
            f"{name}: catalog and manifest metadata mismatch",
        )
        skills_dir = plugin / "skills"
        inside(skills_dir, plugin)
        require(skills_dir.is_dir(), f"{name}: missing skills directory")
        skills = sorted(skills_dir.iterdir())
        require(bool(skills), f"{name}: at least one skill is required")
        for skill in skills:
            require(skill.is_dir(), f"{skill}: expected a skill directory")
            inside(skill, skills_dir)
            skill_file = skill / "SKILL.md"
            inside(skill_file, skill)
            validate_skill(skill_file)
            skill_count += 1
    actual = {path.name for path in (root / "plugins").iterdir() if path.is_dir()}
    require(actual == registered, "Plugin directories and catalog registrations differ")
    return len(registered), skill_count


def main():
    try:
        plugins, skills = validate()
    except (OSError, ValueError) as error:
        print(f"Validation failed: {error}", file=sys.stderr)
        return 1
    print(f"Validated {plugins} plugin(s), {skills} skill(s), and both marketplace catalogs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
