# workflow-kit

Composable agent skills and plugins for simpler developer workflows, for
**GitHub Copilot CLI** and **Claude Code**.

Start with small, explicit workflows. Extend them to other use cases without
turning every skill into a service.

## Available now

| Plugin | Skill | Behavior |
| --- | --- | --- |
| `pr-workflows` | `pr-triage` | On-demand, read-only summary of PR review feedback and CI failures, with bounded next steps. |

This repository provides two marketplace catalogs backed by the same plugin and
skill files. It does not install a daemon, enable monitoring, modify PRs, merge
code, or create agent sessions.

## Install

Use a current client release with plugin marketplace support. Install only in
the client you want to use; neither client is configured automatically.

### GitHub Copilot CLI

```shell
copilot plugin marketplace add Wenting-Luo2993/workflow-kit
copilot plugin install pr-workflows@workflow-kit
```

Invoke the installed `pr-triage` skill explicitly in your conversation and give
it a GitHub PR URL. Use the client's skill picker if needed; invocation naming
can differ between client versions.

### Claude Code

```shell
claude plugin marketplace add Wenting-Luo2993/workflow-kit
claude plugin install pr-workflows@workflow-kit
```

In Claude Code:

```text
/pr-workflows:pr-triage https://github.com/OWNER/REPOSITORY/pull/NUMBER
```

The skill uses the GitHub CLI (`gh`) for read access. Authenticate it separately
with an account authorized for the target repository. Never share tokens in
prompts or logs. Client permissions still apply; the skill does not grant access.

The plugin uses the shared `.claude-plugin/plugin.json` manifest convention
(supported as a legacy manifest by Copilot) and the conventional `skills/`
directory. These catalogs target CLI plugin installation, not automatic
availability in every IDE or hosted agent.

## Layout

```text
.github/
  plugin/marketplace.json             Copilot catalog
  workflows/validate.yml               Model-free scaffold checks
.claude-plugin/marketplace.json        Claude Code catalog
plugins/
  pr-workflows/
    .claude-plugin/plugin.json         Shared plugin manifest
    skills/pr-triage/SKILL.md          Shared workflow instructions
scripts/
  validate.py                         Dependency-free structural validator
  test_validate.py                    Validator regression tests
CONTRIBUTING.md                        Adding plugins and skills
```

## Extend

To add a skill, create `plugins/<plugin>/skills/<skill>/SKILL.md` with `name`
and `description` frontmatter and focused instructions. To add a plugin, also
create its `.claude-plugin/plugin.json` and register the same entry in both
marketplace catalogs. See [CONTRIBUTING.md](CONTRIBUTING.md) for the exact local
conventions and safety expectations.

Run the same checks as CI with Python 3.11 or newer; no packages or model calls
are required:

```shell
python scripts/validate.py
python -m unittest discover -s scripts -p "test_*.py"
```

These are structural scaffold checks, not native client validators. Client
installation, discovery, and invocation need separate manual verification;
passing CI does not establish cross-client runtime compatibility.

## Planned: event-driven workflows

A possible future PR monitor could detect active review comments and failed
builds, then propose a bounded task for the appropriate client:

```text
watcher -> event normalization / deduplication
        -> client-specific session adapter -> bounded execution
```

The watcher would own persistent scheduling, polling/webhooks, retry limits,
and credentials. Event processing would deduplicate by repository, PR, head
revision, and event identity. A client adapter would require an explicitly
supported session API and user authorization; skills alone cannot create
sessions. Execution would need task boundaries, least privilege, time/cost
limits, audit records, and explicit approval for mutations.

**None of this background infrastructure is implemented.** The current skill
only inspects a PR when requested. Proposed next steps are richer on-demand
triage, fixture-based client compatibility checks, and only then an opt-in
watcher/adapter prototype. No unattended fixes or auto-merge are enabled.

## References

- [Copilot plugin reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference)
- [Copilot marketplaces](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/create-and-share-plugin-marketplaces)
- [Claude Code marketplaces](https://code.claude.com/docs/en/plugins/create-marketplace)

## License

Licensing remains undecided. No open-source license has been selected; a public
repository alone does not grant an open-source license.
