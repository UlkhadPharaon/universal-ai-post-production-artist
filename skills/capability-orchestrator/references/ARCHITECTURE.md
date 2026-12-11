# Architecture

This is a coordination layer, not a new execution engine. It consumes metadata from Hermes and bounded local inventories, gives the active agent compact candidates, and persists validated project handoffs. Hermes, specialized skills and existing tools still execute. A specialist can own its entire node; a complex adapter may keep its native plan beside the universal manifest.

`Task → requirements → capability shortlist → live verification → selected specialist → workflow DAG → artifacts + QC → lessons`

| Existing mechanism inspected | Reuse / boundary |
|---|---|
| Hermes skills catalog and resolution | Active names, declared aliases, platform/disabled gates; skill instructions loaded separately with `skill_view`. |
| Hermes native and MCP discovery | Static schema discovery + cached server inventory, live reconciliation with tool search/description. |
| Dynamic Workflow | Bounded fan-outs, waves and independent refutation. Do not clone it. |
| Kanban Video Orchestrator | Durable coordinator for explicitly approved multi-agent projects; its profile bootstrap is not an implicit action. |
| Dispatcher / route | Model selection is explicitly not this skill’s job. Do not invoke for routine coordination. |
| `delegate_task` | Independent bounded execution when appropriate, with explicit brief, capabilities, output contract and evidence. |
| Layers 1–3 / motion router | Intent; discipline arbitration; execution and QC; motion-specific direction/still gates. |
| Skill Smith / memory | Review approved reusable changes as skills; shared memory remains for durable cross-task facts only. |
| Jordan capability audit | Historical starting point; counts, model, server and engine observations do not override the live runtime. |

No database, no embedding service, no routing API, no new vendor or tool permissions. `orchestrator.py` indexes and searches. `workflow.py` validates artifacts and stores atomic local checkpoints. `sources.json` holds bounded discoverable roots, reviewed annotations, small synonym groups and cross-system relationships. Capability and project data live outside the skill package. See the specialized references from the user guide.
