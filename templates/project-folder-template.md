# Project Folder Template

Every brief gets a project folder. Copy this structure (or let the orchestrator create
it at stage 1):

```
projects/<brief_id>/
├── brief.json                  # the ingested brief (immutable after stage 1)
├── production-status.json      # stage machine state (schema: production-status)
├── context/
│   ├── business-profile.yaml   # copy of the business profile used (for audit)
│   └── style-dna.md            # if references were analyzed
├── assets/
│   ├── source/                 # supplied + sourced raw assets (with license manifest)
│   ├── generated/              # AI-generated assets (prompt recorded per file)
│   └── licenses.md             # every asset → source → license → date
├── script/
│   ├── script.md               # final script
│   └── vo/                     # voiceover segments + transcript (word-timed)
├── build/
│   ├── compositions/           # engine sources (HyperFrames project, etc.)
│   ├── intermediates/          # lossless/high-quality renders (NEAR-lossy only)
│   └── frames/                 # extracted QC frames, contact sheets
├── deliverables/
│   ├── master/                 # highest-quality artifact + sha256
│   ├── derivatives/            # platform copies (encoded ONCE from master)
│   └── delivery-record.json    # schema: delivery
├── qc/
│   ├── automated-report.txt
│   ├── visual-review.md
│   └── approvals.md            # gate decisions with timestamps
└── archive/                    # stage-17 leftovers: logs, superseded versions
```

## Rules

1. `brief.json` is immutable; changes arrive as new revision-request files.
2. `production-status.json` is the ONLY resume point — write it after every stage.
3. Intermediates stay high quality; delivery copies are encoded once from the best
   source. Never re-encode a delivery derivative.
4. `assets/licenses.md` is mandatory before stage 16 (delivery).
5. Superseded versions move to `archive/` with their sha256 — never deleted.