# User guide · Capability Orchestrator

Invoke `/capability-orchestrator` or use `skill_view` to load it. On Windows Bash, replace `<script>` with the quoted `$HERMES_HOME/skills/capability-orchestrator/scripts/orchestrator.py`. Use the Hermes venv Python (Python ≥3.11, `ruamel.yaml` and `jsonschema` available there). No setup installs or provider switches are required on the tested host.

| Operation | Example |
|---|---|
| Reindex | `python <script> refresh` |
| Find | `python <script> search "educational vector illustration" --output html --kind skill` |
| Explore adjacency | `python <script> search "production" --related skill:creative-intelligence-layer2` |
| Probe | `python <script> probe cli:ffmpeg engine:blender` |
| Compose | `python <script> compose plan.json` |
| Validate / start | `python <script> validate plan.json`; `python <script> init plan.json project-dir` |
| Check | `python <script> ready project-dir` |
| Record / recover | `python <script> record project-dir node payload.json`; `python <script> retry project-dir node payload.json` |
| Learn | `python <script> learn lesson.json`; `python <script> recall "artifact drift fallback"` |

Read in this order: [Architecture](ARCHITECTURE.md) · [Registry](CAPABILITY-REGISTRY.md) · [Routing](DISCOVERY-AND-ROUTING.md) · [Workflows](WORKFLOW-ORCHESTRATION.md) · [Learning](PROCEDURAL-LEARNING.md) · [Integration](HERMES-INTEGRATION.md) · [Test results](TEST-RESULTS.md) · [Limitations](LIMITATIONS.md) · [Changelog](CHANGELOG.md).
