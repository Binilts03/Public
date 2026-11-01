# External Capability Substrate — A/B/C/D Falsification Benchmark

## Research note

[When Better Tool Retrieval Did Not Improve Measured Agent Tool Use](docs/research/agent-tool-retrieval.md) (1 November 2026) reports the gateway pilot's offline retrieval results, paired OpenCode tool-use grades, and a synthetic context-reduction experiment. It explains the [experimental figure](docs/research/tool_retrieval_evaluation_figure.svg), methods and limitations. The article cites the exact baseline code revision; it does **not** claim improved coding accuracy, production readiness or reduced total agent costs.

Locked scope: OpenCode + Claude API first, ~1k corpus, new repo.

North-star: can one substrate give harnesses large-universe access with materially less burden/pollution than modern MCP gateway + native deferred Tool Search, preserving real typed tools and native permissions? If A/B ≈ C/D after fair eval: stop, use modern MCP + Tool Search.

Arms:
- A: one MCP gateway + native deferred search + ordinary results
- B: A + enriched metadata + specialized retrieval/rerank, still demand-loaded
- C: B + high-confidence 0–N prefetch + native fallback, abstention allowed
- D: C + bounded deterministic projection + lossless ref

See `corpus/`, `tasks/`, `harness/`, `evals/`. Decisions in `docs/adr/`.

History preserved: prior skill-discovery proposal cleared in commit `9af998d`, not rewritten.
