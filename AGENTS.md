# K3D — agent instructions

Kalico printer configuration; start from `printer.cfg` and trace the relevant
includes. Keep this entry near 3.5 KB. Preserve the existing separation between
`[constants]`, user-tunable `_PRINTER_VARS` and swappable hardware profiles.

## Execution boundaries

Finish the user's requested outcome and verify the affected behavior. Read only
references relevant to that task, expanding when dependencies require it.
Historical audits, migration guides, changelogs and handoffs are context, not new
assignments or proof of the current machine state. Preserve unrelated dirty work.
Local checks do not establish deployment, calibration or physical qualification;
report what was actually checked and what remains unverified. A release or deploy
request still needs applicable evidence; never describe an untested result as proven.

## Verification and rollback

When rolling back a multi-system change, revert ALL systems touched — not just the primary target. Enumerate every host/service/config modified during execution and restore each one. Don't wait for the user to remind you that you forgot a system.

Never present confidence you haven't earned through actual verification. If a doc says "X works this way," do not repeat that claim to the user until you have independently confirmed it with real commands and real output. Stating something as validated when you haven't tested it is lying — even if the doc said it first.

If exploration reveals that a setup doc, plan, or user-provided spec has a false core premise (e.g., hardware capability that doesn't exist), STOP immediately. Tell the user the premise is wrong with measured evidence. Do not proceed with a fallback path, do not repeat the doc's claims, and do not execute a degraded version of the plan. A 5-minute discovery that kills a plan is better than a full deploy-debug-rollback cycle that wastes tokens and leaves the system worse.

When a reviewer or auditor challenges your assumptions, do not dismiss the finding — re-examine your evidence. If you can't point to concrete command output that proves your position, you don't have a position.

The false-premise stop applies to the invalid plan and its dependent actions;
continue independently useful authorized work. Do not silently substitute a
fallback or ask the user to choose among options without an evidence-based call.

## Task routes

| Task | Read |
| --- | --- |
| Pick up assigned work | [Open issues](docs/open-issues.md): entries there are assignments, unlike audits |
| Config or macro edit | `printer.cfg`, affected files under `custom/`, callers and included definitions |
| Constants refactor | [Constants guide](docs/kalico-constants-migration-guide.md) |
| Python macro migration | [Python guide](docs/kalico-python-macros-migration-guide.md); installed Kalico helper API |
| Kalico or Beacon behavior | [Local source index](docs/local-docs-index.md) |
| Pi host, network or logs | [Host notes](docs/host.md) |
| Camera setup | [Camera notes](printcam-setup.md), `crowsnest.conf` |
| Revisit past audit | [Dated audit](docs/kalico-config-audit-2026-05-08.md); check current files before applying findings |

Before config deployment, resolve includes and variable/parameter references,
compare affected local files with the actual host, preserve saved variables and
SAVE_CONFIG calibration, and inspect current-session logs. Absolute printer paths
may be unavailable locally; absence is not proof of an undefined runtime feature.
Record static checks separately from printer tests. Do not infer a deployment
transport or host identity from another printer's repository.

## Shared fleet infrastructure

Read [the fleet route](docs/fleet.md) before changing shared macros or their
interfaces. Doomcube is the master; K3D and Rat Race retain documented integration
exceptions. Tri-Zero's rebuild in mini-trip adopts this infrastructure. Snapmaker is excluded.
A master update requires consumer impact review, not blind file synchronization.

## Owned gear

What Matthew already owns is the Deal Board's `have` collection (ArtifactData `list`,
url https://claude.ai/artifact/VdaPATmib92D1iMptLhAAd). Read it live before recommending a
purchase, parts list or upgrade; never copy the list into this repo.
