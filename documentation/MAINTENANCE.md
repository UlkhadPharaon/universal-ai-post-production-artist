# Maintenance & Upgrade Guide

## Versioning rules

- Framework version lives in `manifest.yaml` + `CHANGELOG.md` (SemVer).
- Every change to a skill, schema, workflow, or script = a CHANGELOG entry.
- Schema changes are additive within a minor version; breaking schema changes require
  a major version + migration note.

## Upgrade procedure (safe order)

1. Snapshot: `git tag pre-upgrade-<date>` (or copy the directory).
2. Apply changes.
3. Re-run `environment/audit_env.sh` — confirm no dependency drift.
4. Re-run `tests/smoke_test.sh` — engine integrity.
5. Re-run the validation suite (`tests/validation-suite/`) — at minimum the tests
   touching what changed.
6. Update `documentation/validation-report.md` with new evidence and dates.
7. Only then bump `manifest.yaml` version and move CHANGELOG `[Unreleased]` → version.

## HyperFrames engine upgrades (the risky one)

- HyperFrames evolves fast. NEVER fleet-upgrade blindly.
- Procedure: upgrade in a scratch project → render one known-good composition →
  compare output frames + specs against the pinned version → only then update the pin.
- Record the pinned version per project in `production-status.json`.
- Windows-source lesson: some upstream install scripts overwrite local patches;
  re-apply patches after every upstream install and note them in the skill.

## Skill maintenance

- A skill is trustworthy only with evidence. When a production exposes a wrong step,
  pitfall, or missing check → patch the skill in the same session (learning loop).
- Quarterly: re-run the capability audit pattern (inventory → classify → prune).
  Archive skills that failed in production; delete skills redundant with newer ones.
- Never let a skill claim a dependency the environment audit shows missing — the
  audit is the source of truth for capability.

## Data & privacy maintenance

- `business-onboarding/profiles/` contains client data: keep it out of public repos,
  rotate on staff change, refresh per the profile's `last_verified` rule.
- `.env` never leaves the machine. If a key leaks: rotate at the provider, then purge
  logs (`installers/install.log`, project `archive/`) — grep for the key NAME first.

## Rollback

- Project-level: `production-status.json → versions[]` keeps sha256 + paths of prior
  artifact versions; delivery can be re-pointed to any archived version.
- Framework-level: git revert or directory snapshot restore; re-run smoke test after.

## Health checks (operator routine)

- After any OS/package update: smoke test.
- Before any deadline-heavy week: validation suite subset (render + QC + audio path).
- When a remote service starts failing: minimal-call test per service, record the
  gap in the project status, switch adapter per compatibility matrix — never silent.