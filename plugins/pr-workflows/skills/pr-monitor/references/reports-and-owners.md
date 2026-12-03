# Owner notifications, decisions, and living reports

## Bounded owner batch

Only send when the recipient would do something different. Batch new work for
one verified owner across PRs, preserving PR/iteration/head and exact comment,
thread, run or group URLs. Use stable incident/batch IDs for reconciliation.
Include freshness/partial-access caveats and expected bounded outcomes.

State that monitor evidence is agent-authored context, not a user permission
grant. Respect provenance rules; do not impersonate the user, bypass a denied
relay, switch the owner into autopilot, approve a plan, or answer a blocked
question on their behalf. Owner-specific tool/repository/publication rules win.
Default requests are to investigate and report; never infer code-fix authority
from an enrollment or a scheduled wake.

Request one acknowledgment and then only material outcomes or blockers to the
monitor, with evidence links and disposition/coverage IDs. Ask owners to work
independently, without routine parent updates or standalone completion pings.
Do not ping for status merely to fill a report. Retain notes. Owner claims are
not verified outcomes: reconcile with current provider evidence.

Already-owned incidents keep their assignment through pushes/retries. Send a
deduplicated guidance-only update only when newly authorized guidance actually
changes action; do not reissue the fix. Resolve/supersede work from verified
live evidence, not a disappearing item on an incomplete page or an acknowledgment.

## Optional owner scope/disposition policy

Apply the following policy only if the **importing user explicitly opts in**.
Record the choice; it is not portable authorization for another deployment.
Include it with new actionable assignments, but say that the owner still needs
its own existing authority for edits, replies, resolutions and publication.
The monitor itself never performs these actions.

1. A narrow, proper fix may proceed without **additional scope approval** only
   when the owner is already authorized to do the work and the full blast
   radius stays within the current PR footprint. Verify the current head's
   target-relative diff before starting and before publication. Include required
   tests, generated files and config. Touching only existing paths is not enough
   if a shared contract, behavior or ownership boundary expands. Keep generic
   code generic; no unrelated cleanup.
2. If a proper fix needs a new file (including a test), wider shared contract,
   or uncertain scope, pause for the exact decision. For a medium-sized or
   larger infrastructure refactor, inspect comparable target/pre-change cases.
   Only if concrete evidence establishes the same pre-existing issue, this PR
   did not introduce/materially worsen it, and no proper in-scope fix exists,
   may an independently authorized owner reply to that **specific** thread with
   file/function examples and revision-pinned code links, the required refactor,
   why it exceeds scope, and remaining risk. Verify the reply succeeded before
   an authorized native Won't Fix disposition. Keep all other cases open and
   surface the decision. Precedent does not prove safety.
3. Treat each comment independently. Never dismiss a PR-introduced regression
   based on similar old code. No authorization is inferred for reviewer changes,
   CI requeues, merges, flights, publication, or overriding an explicit stop.
   On GitHub, do not invent an ADO Won't Fix state; a documented disposition
   and permission to resolve are distinct.

## Native living-report contract

The skill orchestrates existing host tools; it ships no native report API.
Use only a verified native report adapter chosen by the user. For Copilot Pages,
load the available `loop-pages` skill and its required references before
operations; use native Page content, not a substitute visual canvas. For Claude
artifacts, verify actual supported native discovery/read/create/update APIs in
this host. If none exist, label the option unavailable. Never fabricate an API
or quietly replace a requested surface with local files.

Keep one stable report per owner, with separate PR sections, current snapshot,
active discussions, decisions, and history. The registry is keyed by owner,
not PR, so two PRs do not create two reports. Preserve adapter and stable ID/URL
across pauses, resumes and added PRs.

Before creating, consult the registry and search supported native storage for
an existing owner report. Partial search is not proof none exists: ask for its
URL or reconcile discovery before creation. If an existing report is
inaccessible, retain its identity/link and report access blocked; do not create
a replacement. Reserve a pending creation/update in the registry **before**
writing. After an uncertain response or unavailable readback, reconcile by
stable ID/receipt/search rather than repeating the mutation. Do not mark coverage
verified without successful content readback.

Coverage keys are owner + PR + thread/comment or verified disposition event.
Coverage and fixes are separate ledgers. A missing table/report update does not
reassign a fix. On first resume, request missing coverage for verified open
comments only once; record pending updates to prevent duplicate report-only
requests. Ask for the actual native report link and covered events, or a
specific blocker, not a generic status.

Briefly cover all substantive active comments and retain links to original
discussions. Update in place for new comments, verified fixes, reopenings and
dispositions. Move addressed items into history, distinguishing
addressed-but-open, confirmed fixed, deferred, and Won't Fix. Do not infer
confirmed fixes from owner assertions, closed threads alone, or a new push.

For each decision/scope-expansion/Won't Fix candidate:

- Link the original discussion and clearly separate **Observed** evidence from
  **Proposed/requested** behavior. Explain blockers, dependencies, tradeoffs,
  realistic options, recommendation and the precise decision. Do not assume
  approval.
- Use verified full-viewport screenshots for available UI context; otherwise
  use a clearly labeled diagram/mock/example. Do not portray a proposal as
  observed behavior or capture unrelated sensitive content.
- Under the comment or clearly named proposal use the exact table below. One
  repo-relative path per row, concrete action, and **Yes**, **No**, or
  **Unknown** verified against the current target-relative diff. A proposed new
  file is not already created by this PR. If no file changes are proposed, say
  so rather than inventing rows. The report is not authorization to edit.

| File | Proposed action | Already touched in PR? | Created by PR? |
| --- | --- | --- | --- |

## Cycle table

Post exactly one six-column table per actual cycle, even no-change/partial
cycles. One row per PR watched at its start, including newly closed PRs.
Previously closed PRs are skipped. The exact headers are:

| PR | Owner session | Pipeline status | Active review comments | Owner response | Needs your attention |
| --- | --- | --- | --- | --- | --- |

Use `[session](<verified app URL>)` with lowercase `session` only; no guessed
links. Use `session link unavailable` when appropriate. Keep live counts separate
from last-good history; show partial/unknown explicitly. The **Owner response**
cell distinguishes pending send, accepted/delivered, acknowledged, claimed
outcome, and verified outcome, plus native report link/readback caveats.
**Needs your attention** is `None` unless there is a concrete decision, report
access blocker, or verified sign-off/approval. Do not add a seventh Page/report
column or extra status tables.
