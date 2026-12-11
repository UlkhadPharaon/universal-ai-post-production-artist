# Installing this capability into any agent

The Lab holds the master copy of the skill; a profile holds a working copy that
is regenerated, never hand-copied. That means any agent can be brought to this
level from the Lab alone, and the Lab stays the only place an edit is made.

## Sync (the only sanctioned copy path)

```bash
# preview first, then apply
bash "F:/AI-POST-PRODUCTION-LAB/11_AGENT_BOOTSTRAP/scripts/bootstrap.sh" --profile jordan --dry-run
bash "F:/AI-POST-PRODUCTION-LAB/11_AGENT_BOOTSTRAP/scripts/bootstrap.sh" --profile jordan --apply \
    --seed-env "$LOCALAPPDATA/hermes/profiles/jordan/.env"
#
& "F:\AI-POST-PRODUCTION-LAB\11_AGENT_BOOTSTRAP\scripts\bootstrap.ps1" -Profile jordan -DryRun
& "F:\AI-POST-PRODUCTION-LAB\11_AGENT_BOOTSTRAP\scripts\bootstrap.ps1" -Profile jordan \
    -SeedEnv "$env:LOCALAPPDATA\hermes\profiles\jordan\.env"
```

`--seed-env` copies an existing `.env` so a new machine needs no manual paste;
keys are appended end-to-end only when a key from `.env.template` is absent.
Secrets never enter the Lab — only `.env.template` is versioned there.

## Test a bootstrap without touching a real profile

Run the installer against a sandbox: a fake `LOCALAPPDATA` for the profile
directory and a fake `HERMES_HOME` for Hermes config (Hermes honours
`HERMES_HOME` for its config file, so `hermes config set` writes there instead
of the live one):

```bash
SCR=<scratch>/boot-test; mkdir -p "$SCR/Local/hermes/profiles" "$SCR/agent-home"
printf 'PIXABAY_API_KEY=...\nCOVERR_API_KEY=...\n' > "$SCR/seed.env"
LOCALAPPDATA="$SCR/Local" bash .../bootstrap.sh --profile testagent --apply --seed-env "$SCR/seed.env"
```

Expect: skill copied, `.env` seeded, MCP connected, `stock.py check` 4/4 OK.
Omit `HERMES_HOME` for the MCP step so it writes the real config (that value is
idempotent and is the state you want anyway).

## Windows pitfalls that cost time here

- **`$PSScriptRoot` is empty while a PowerShell `param()` default is
  evaluated.** A `-LabRoot` default that calls `Split-Path -Parent
  $PSScriptRoot` throws. Resolve script-relative paths in the body, not in the
  parameter default; keep an explicit `-LabRoot` override as the fallback.
- **MSYS path conversion is disabled for native Windows binaries** in this
  shell: `python.exe` cannot open `/f/...`, so convert `/f/x` → `F:/x` before
  passing any path to a native tool (python, hermes). Plain `pwd` is fine for
  bash-internal file operations.
- **A test profile's gateway keeps running and holds its directory.**
  `rm -rf <profile>` then fails with "Device or resource busy" on
  `state.db`/`gateway.lock`. Kill the PID recorded in the profile's
  `gateway.lock` from a shell outside the gateway before deleting; the guard
  inside an agent session refuses to stop a gateway process.
- **`hermes mcp add --auth header` writes `Authorization: Bearer <key>`.**
  Servers that want a named key header (Coverr: `x-api-key`) reject it —
  configure with `hermes config set` instead (recipe in SKILL.md).
