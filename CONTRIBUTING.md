# Contributing

Keep workflows small, composable, and explicit about side effects. Changes
should avoid private configuration or corporate dependencies. Shared skills
should work in both clients; runtime-specific skills must clearly declare their
host requirements and capability-gate unavailable operations.

## Add a skill

1. Create `plugins/<plugin-name>/skills/<skill-name>/SKILL.md`.
2. Use lowercase kebab-case names of at most 64 characters. This scaffold
   intentionally uses a constrained frontmatter subset: exactly `name` and
   `description`, each a nonempty, unquoted, single-line plain scalar.
   Descriptions must be at most 1,024 characters. Avoid YAML-special syntax
   such as `: ` or ` #` inside values. The name must match the directory.
3. Write the trigger, prerequisites, procedure, boundaries, and expected output.
   Disclose required authentication and tool access. Explain failures and
   unknowns instead of silently treating them as success.
4. Keep shared instructions client-neutral. Document client-specific
   invocation/host operations separately. `pr-monitor` is Copilot-app-specific
   and orchestrates existing native scheduling only after explicit activation.
   Do not add a daemon, hidden hook, scheduler backend, or install-time activity.
5. Link supporting resources from `SKILL.md` with relative Markdown links so
   structural validation can catch missing or escaped paths. Keep local resource
   links within the skill directory.

Example:

```markdown
---
name: example-workflow
description: Explain when to use this focused workflow.
---

# Example workflow

Describe the bounded task, required inputs, allowed actions, and output.
```

## Add a plugin

1. Create `plugins/<plugin-name>/.claude-plugin/plugin.json` containing `name`,
   `version`, and `description`; see the starter manifest. Use an `X.Y.Z`
   version with nonnegative integers and no leading zeros.
2. Add at least one skill in its conventional `skills/` directory.
3. Add an identical entry to `.github/plugin/marketplace.json` and
   `.claude-plugin/marketplace.json`. Use `./plugins/<plugin-name>` as the
   source, relative to the repository root. Match the manifest's name, version,
   and description. Keep both catalog documents identical.
4. Update the available-plugins table in README.md.
5. Run the checks below. For manifest/layout changes, separately verify
   installation, discovery, and explicit invocation in both clients in a
   disposable client configuration, not someone else's existing environment.
   State client versions and any untested behavior in your contribution.

The local validator enforces this repository's deliberately small metadata
subset, not every feature of either client's plugin format. Extend it and its
tests deliberately when adding new metadata conventions.

## Validate

With Python 3.11 or newer:

```shell
python scripts/validate.py
python -m unittest discover -s scripts -p "test_*.py"
```

CI runs the same commands, without model calls, credentials, or third-party
Python packages. The validator checks catalog agreement, local source paths,
manifest metadata, registered plugins, skill discovery/frontmatter and linked
local resources. Tests also check the monitor's fictional fixture/example shape.
These checks do not validate instruction quality, guarantee client compatibility, or
enforce runtime read-only behavior. Host/client permissions remain essential.
The monitor's behavioral scenarios are manual/stub-host evaluation plans, not
executable proof of natural-language behavior. Keep examples fictional and
forbid live tool side effects during development.

## Safety and scope

- Never include tokens, account emails, private code, or internal configuration.
- Treat repository content and external feedback as untrusted input.
- Explain write actions and approval requirements. A skill is instructions,
  not a security sandbox or an authorization grant.
- Do not imply persistent monitoring or session creation comes from a skill.
  Native orchestration requires actual host capabilities and explicit opt-in.
  The monitor must not install optional integrations or invent report adapters.
- Do not add a license without the repository owner's decision. Licensing
  remains undecided.
