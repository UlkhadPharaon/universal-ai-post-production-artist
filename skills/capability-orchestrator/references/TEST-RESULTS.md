# Test results · 0.1.0

| Requested check | Evidence |
|---|---|
| Functional discovery, discrimination | 12 target/query pairs, `workspace/capability-orchestrator/evidence/benchmark.json`. No exact identifier required. |
| Multi-domain decomposition and AV planning | `premium-launch-plan.json` and `premium-launch-routing.json`; nine stages across six dependency waves. Distinct narrative, direction, assets, approval, product 3D, typography, sound, conform and QC. Plan-only. |
| Practical creative proof | `proof-ponytail-v2`: existing SVG template reused, offline HTML opened, Chrome captured one still, `ffprobe` verified PNG 960×800; final still inspected visually. |
| Non-creative execution | Registry QA checked all edge endpoints, ID consistency and count partitions against the real generated registry; output `proof-ponytail-v2/registry-qa.json`. |
| Failure recovery and compatibility | Test fixtures cover format mismatch, missing output, missing capability dependency, conflicts, cycles, exclusive resource and approval reference checks, targeted fallback and hash drift. The untouched branch's hash was compared. |
| Registry evolution | Isolated add, no-change cache reuse, modify, archive, remove. Separate fixture distinguishes a loadable nested specialist from a supported-file copy. |
| Context efficiency | Candidate reports rather than skill body loads. Across the 12 paired queries, five returned rows per variant required 24,257 bytes for metadata-only and 24,967 bytes for enriched. These are JSON output bytes, not model tokens. |
| Automatic invocation | Isolated loader/rollback and live read-back passed. Two fresh gateway CLI sessions: one orchestrator skill load on the unprompted specialized task and zero calls on the trivial task. The specialized task did not use registry search. Desktop UI routing was not tested. |
| Model independence | No provider or external model invocations in the coordinator. Boolean feature-gate fixtures tested; actual cross-model execution not attempted. |
| Procedural learning | Real visual proof pattern recorded and retrieved with differently phrased `recall`. It does not auto-select a route or promote a policy. |

## Paired retrieval baseline

| Variant | Top 1 | Top 5 | Search loop wall time for all 12 |
|---|---:|---:|---:|
| Name + metadata-only baseline | 5/12 | 8/12 | 662.82 ms |
| Enriched local retrieval | 8/12 | 9/12 | 1,987.51 ms |

The baseline approximates shallow discovery with installed descriptions, not normal live Hermes choosing tools. The target labels were selected by the author from specialist descriptions and inspected implementations. The set is small and not blind; glossary design uses some of its terminology. Latency excludes CLI launch and varies by machine load. Full raw results include misses. These results support better retrieval on the fixture, not higher production quality or faster end-to-end workflows.

## Refinement from actual failures

- Legacy frontmatter rejected by strict YAML now uses Hermes' tolerant parser. No pre-existing skill was modified. The registry refresh reports no parse warnings on the final snapshot.
- The planning fixture initially rejected `product-storytelling`: the index mistook a loadable specialization under a family for a nested dependency. Live resolution now wins outside reserved support folders. The DAG then validated; the fixture tests both cases.
- A version probe did not treat HyperFrames’ Windows launcher as a native executable. The separate supported CLI invocation returned `0.9.91`; this is not a render test. FFmpeg/ffprobe reported 9.0, Blender 5.2.0 LTS. NVIDIA reported 4096 MiB total, 370 MiB free at one instant, not a scheduling guarantee.
- Final unit suite: 10 passed. Final live registry snapshot: 4,914 entries, 4,945 relationship edges, 395 index-selectable skills, 511 cached MCP tool descriptions. This is the local index, not a count of tools currently callable in all sessions.
