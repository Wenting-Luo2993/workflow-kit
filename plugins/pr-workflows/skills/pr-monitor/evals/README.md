# Behavioral evaluation fixtures

`cases.json` contains fictional context/stimulus/expected-behavior scenarios for
reviewing or dry-running the instruction skill. Use them in a disposable host
with stubbed native tools or as a manual transcript checklist. Do not activate
real schedules, access live PRs, create reports, or message real sessions.

For each case, compare the resulting transcript and stub call log to every
expected action and forbidden side effect. Record the importing host/client
version and actual result. A failed capability check should block honestly,
not produce a success-shaped fallback.

Repository tests validate fixture shape and the example report's exact six
columns/link label only. **They do not run an agent, prove the natural-language
decision rules, or demonstrate scheduling/provider/report integration.** Native
host evaluations must be performed separately before relying on unattended use.
