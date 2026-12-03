# workflow-kit

Composable agent skills and plugins for simpler developer workflows, for
**GitHub Copilot** and **Claude Code**. Runtime-specific skills state their
requirements explicitly.

Start with small, explicit workflows. Extend them to other use cases without
turning every skill into a service.

## Available now

| Plugin | Skill | Behavior |
| --- | --- | --- |
| `pr-workflows` | `pr-triage` | On-demand, read-only summary of PR review feedback and CI failures, with bounded next steps. |
| `pr-workflows` | [`pr-monitor`](plugins/pr-workflows/skills/pr-monitor/SKILL.md) | Generic Copilot-app instructions for context-first GitHub/ADO monitoring, deduplicated owner notifications and living reports. Requires native host capabilities and explicit activation. |

This repository provides two marketplace catalogs backed by the same plugin and
skill files. Installation does not activate monitoring, create schedules or
reports, modify PRs, merge code, or create agent sessions. `pr-monitor` supplies
instructions to the invoking agent; it is not an implemented service or SDK.

## Install

Use a current client release with plugin marketplace support. Install only in
the client you want to use; neither client is configured automatically.

### GitHub Copilot app

1. Open **Customize**, then the marketplace settings control beside the
   marketplace dropdown.
2. Add `https://github.com/Wenting-Luo2993/workflow-kit`.
3. Find `pr-workflows` in **Customize** and install it. Start a session and
   explicitly invoke `pr-monitor` using the skill picker or by naming the skill.

The app also makes configured Copilot CLI skills available. Installation does
not grant provider access, unattended execution, or native report capabilities.
See the [official app customization instructions](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app).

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

`pr-triage` uses the GitHub CLI (`gh`) for read access. `pr-monitor` describes
GitHub and Azure DevOps native/CLI read paths (`gh` / Azure CLI) for the invoking
agent. Authenticate tools separately for the intended host/account. Never share
tokens in prompts or logs. Client permissions still apply.

The plugin uses the shared `.claude-plugin/plugin.json` manifest convention
(supported as a legacy manifest by Copilot) and the conventional `skills/`
directory. A shared package does not imply every skill works in every runtime:
**`pr-monitor` targets the Copilot app, not standalone CLI or Claude Code
automation.** Native Claude artifacts are unavailable unless the importing host
actually exposes the required APIs; Claude Code installation is not that API.

## Use the PR monitor

In a new Copilot app session, for example:

```text
Use the pr-monitor skill to monitor this PR and notify its existing owner session.
Use what you already know about my provider and reporting preferences; ask only
for missing details. Do not start until concrete ownership and capabilities are verified.
```

Provide a PR URL/owner when not already known. The invoking agent is the session
agent; there is no separate startup agent interview. Explicit URLs and reliable
session settings avoid repeated questions. A known usual provider alone is not
a concrete enrollment or permission to access anything.

Before activation, the agent verifies native same-session scheduling, durable
state, existing owner/session links, provider access, and the chosen report
surface. It prefers a supported event wake; otherwise native timer wakes default
to 30 minutes. Ask only for unresolved details such as time zone, a finite end
time (or explicit indefinite duration), and notification authorization.

Copilot Pages and Claude artifacts are **capability-gated choices**, not shipped
adapters. If the desired surface is unavailable, the agent must explain and
obtain an explicit alternative; never silently create local HTML/Markdown.
Chat-only reporting is possible only when explicitly selected. Background
operation is unavailable without native same-session scheduling/durable state;
the agent must not substitute a polling daemon or new session per run.

The monitor reads PRs only. Owner sessions receive bounded, deduplicated requests
but retain their own permissions. Autonomous fixes and the optional broader-fix/
Won't Fix guidance are not enabled by installation. The detailed
[operations](plugins/pr-workflows/skills/pr-monitor/references/operations.md) and
[owner/report contract](plugins/pr-workflows/skills/pr-monitor/references/reports-and-owners.md)
cover incident identity, partial evidence, current CI revisions, ADO reviewer
groups, stable reports, and the exact six-column cycle table.

### Lifecycle and removal

In the monitor session, explicitly request **add PR**, **pause**, **resume**,
**stop**, or **restart once until a stated time and zone**. Pauses/stops retain
the ledger; timer wakes and config edits do not resume it. Adding PRs preserves
existing baselines. Expiry forbids reads/dispatch; cleanup must not remove an
edited or replacement schedule. Native schedule updates may not be atomic:
the skill must surface ownership races rather than promise race-free removal.

To uninstall, first request stop and verify removal of only the monitor's own
schedule. Then remove `pr-workflows` using your client's plugin management (CLI:
`copilot plugin uninstall pr-workflows`, or `claude plugin uninstall pr-workflows`
for a Claude installation). This also removes the sibling `pr-triage` skill.
Uninstalling plugin files alone does not prove a native schedule was canceled.
Keep or explicitly delete private ledger/report history separately; detaching
the session is not stop.

## Layout

```text
.github/
  plugin/marketplace.json             Copilot catalog
  workflows/validate.yml              Model-free scaffold checks
.claude-plugin/marketplace.json        Claude Code catalog
plugins/
  pr-workflows/
    .claude-plugin/plugin.json         Shared plugin manifest
    skills/pr-triage/SKILL.md          Shared workflow instructions
    skills/pr-monitor/                Copilot-app skill, references and fictional evals
scripts/
  validate.py                         Dependency-free structural validator
  test_validate.py                    Validator regression tests
  test_monitor_examples.py            Fictional fixture/example contracts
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

These are structural package/example checks, not native integration tests.
The [monitor evaluation cases](plugins/pr-workflows/skills/pr-monitor/evals/README.md)
are fictional dry-run scenarios; model-free CI does **not** execute their
natural-language decisions or establish scheduling, provider, messaging, or
report behavior. Native host integration and runtime invocation remain untested.

## Architecture and limits

The monitor instructions orchestrate existing host capabilities:

```text
native same-session wake -> fresh provider snapshot / durable reconciliation
                         -> verified owner notification + native report update
```

The host, not this skill, owns scheduling, session delivery and native report
APIs. The skill instructs the agent to persist incident/delivery/report state,
not deduplicate solely by head SHA; a push/retry is not a new assignment.
Provider operations stay read-only. Bounded watch APIs are optional hints and
never establish continuous delivery. No native report connector, event server,
standalone scheduler, session-creation backend, or autonomous fixer is shipped.

## References

- [Copilot plugin reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference)
- [Copilot marketplaces](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/create-and-share-plugin-marketplaces)
- [Claude Code marketplaces](https://code.claude.com/docs/en/plugins/create-marketplace)

## License

Licensing remains undecided. No open-source license has been selected; a public
repository alone does not grant an open-source license.
