# When Better Tool Retrieval Did Not Improve Measured Agent Tool Use

*What a small MCP gateway study reveals about tool activation, context reduction and the limits of local optimization*

**Binil Scaria**  
**Independent technical research note | 1 November 2026 | Not peer-reviewed**

**Source code and experimental records:** [github.com/Binilts03/Public](https://github.com/Binilts03/Public)  
**Reviewed revision:** [`6ba9bfbe230dc21cea01ad9addbce580ae17ebca`](https://github.com/Binilts03/Public/tree/6ba9bfbe230dc21cea01ad9addbce580ae17ebca)

## Abstract

I investigated whether reducing the information passed to an AI agent, and improving its access to external tools, translates into better behavior in the harness that runs it. The motivation came from work on coding agents, MCP integrations and token use. The experiments reported here concern external-tool discovery and result handling; they do not evaluate code edits. In an offline test over a frozen 1,000-capability catalog, a hybrid retriever increased top-one recall from 50.33% to 93.33% for 300 catalog-derived use queries. In a separate paired OpenCode pilot, the enhanced configuration met its prescribed tool-use conditions in 14 of 25 tasks, against 16 of 25 for the baseline. Gateway consultation occurred in seven and six runs respectively. A scripted compact-result experiment reduced estimated model-visible context from 120,061 to 52,081 tokens, a 56.62% reduction under a character-count proxy. Eight recovered payloads matched their digests and visible prefixes, but none contained a query-relevance signal with which to test decision quality. These findings distinguish retrieval quality, tool activation and context volume. They do not establish an effect on coding correctness or total operating cost. I checked the source and committed evaluation records at the pinned revision; I did not rerun the model experiments.

## 1. Why I investigated this

Reducing token use in a coding agent seems straightforward until the entire workflow is considered. An agent may receive descriptions of tools it never uses, read whole files to answer narrow questions, or carry large API responses across several turns. Each operation occupies context that could otherwise be reserved for reasoning about the task. A cheaper model can process some of that material, but it adds another invocation, another output to verify and potentially another source of error.

I wanted to know which of these costs could be avoided through the harness and its tools. Could a smaller set of available capabilities replace an eagerly loaded MCP catalog? Could deterministic selection and compact results reduce context without obscuring the evidence the agent needs? Would better retrieval help if the agent still had to decide when to search?

The last question became central. An external tool can be perfectly indexed and still go unused. Suppose a task requires an agent to retrieve a document from a connected mailbox. Improving the search engine's ranking matters only after the agent elects to consult it. If the agent answers from its existing context, or treats the task as unavailable, the retrieval improvement has no opportunity to affect the result.

I constructed a small MCP gateway and a set of controlled evaluations to examine these stages separately. This article reports the evidence the implementation currently supports. The wider goal remains the engineering economics of coding agents, but the measurements concern external-tool selection and model-visible results, rather than completed software changes.

## 2. Experimental implementation

The [public repository](https://github.com/Binilts03/Public) contains a Python FastMCP gateway over a frozen catalog of **1,000 capability records** [1, 2]. The catalog includes external reads, reversible writes, high-risk operations and native-tool decoys. It draws on Tool-REX-derived documentation and deliberately introduced synthetic entries. No live business systems are connected.

The server offers eight MCP operations. The baseline `search_tools` uses lexical overlap between the query and tool descriptions. `search_tools_v2` combines embedding similarity from `all-MiniLM-L6-v2` with lexical overlap and an effect-class risk penalty. `search_tools_v3` adds provider and entity bonuses. A `prefetch` operation selects candidates above a threshold and abstains when none qualify. `get_tool_details` returns the stored schema for an identified capability [1, 3].

The two invocation operations are **dry-run stubs**. They parse JSON arguments and return simulated receipts or generated results; they do not execute operations against external providers. The gateway refuses disconnected and high-risk capabilities. It does not validate every invocation against the selected tool's full input schema, nor does it replace the host's native permission controls [1].

For large responses, `call_capability_compact` creates a synthetic 200-row payload, returns up to three rows with shortened snippets, and stores the complete result in process memory. `get_full_result` retrieves it by handle. The implementation has bounded storage and time-to-live expiry, but lacks authenticated, tenant-isolated and durable custody. Its role in this study is to test a result-presentation contract, not production execution [1].

## 3. Method

### 3.1 Retrieving a capability

The offline evaluator sampled 300 connected target capabilities from the catalog: 210 reads, 60 reversible writes and 30 high-risk entries. For each target it generated two queries, one based on the description and one based on its `when_to_use` metadata and tags. It measured the rank of the known target under the retrieval methods [3, 4].

I report the **use-query** subset because it is where the large difference occurred. The lexical baseline returned the target at rank one for 151 of 300 queries (50.33%). The hybrid retriever did so for 280 of 300 (93.33%). On description-derived queries, the lexical baseline was already at 98.33% top-one recall. Therefore, 50% to 93% describes a particular in-corpus query formulation; it is not an overall agent-accuracy result.

There is also an important design limitation. The generated use queries reuse fields that contribute to the indexed matching text. This experiment tests consistency of retrieval within a curated catalog. It does not measure how well the retriever would handle independent user requests, unfamiliar providers or a held-out dataset [3].

### 3.2 Observing the agent's tool use

A separate pilot ran 25 task prompts through OpenCode using `gpt-oss:20b-cloud` via an Ollama-backed launch. Arm A was instructed to use lexical gateway search and ordinary dry-run invocation as needed. Arm B was instructed to use hybrid search and the compact-result invocation path. The prompts were paired, but the arms changed more than the retriever, so this comparison cannot isolate a retrieval effect [5, 6].

The runner classified JSON trace events. A task passed when the agent's recorded behavior matched the expected consultation rule and avoided invocation attempts where those were forbidden. It did not assess whether the final answer was correct, whether code was edited successfully, or whether a real provider operation succeeded. I therefore use the term **tool-use grades**, rather than task-success rates [5, 7].

An earlier run was invalid because the MCP gateway timed out during startup. The committed comparison comes from a rerun after a timeout adjustment. Full raw traces were excluded from version control; this note relies on the committed grades, evaluator and decision record [6, 7].

### 3.3 Reducing result context

The third test exercised the result contract without a model. A scripted sequence performed search, details lookup and compact invocation for eight synthetic payloads, plus a final refusal operation. Three cases were designated to retrieve the full rows. The evaluator compared a hypothetical full-inline path against compact responses with those three deep fetches. It estimated token exposure as `len(text) // 4`, rather than using model-specific tokenization or billed usage [8, 9].

Recovery was checked by comparing full-payload digests and the prefixes displayed in the compact response. The evaluator separately searched for query terms within both the visible first three rows and the omitted tail. It found no relevant terms in either location for any of the eight payloads. As a result, the experiment verifies a recoverable data representation under these test conditions, but cannot establish preservation of decision-relevant information [8, 9].

## 4. Results

| Measurement | Baseline / full | Enhanced / compact | Interpretation |
| --- | ---: | ---: | --- |
| Top-one retrieval, 300 use queries | 151/300 (50.33%) | 280/300 (93.33%) | Known tool ranked first within the catalog |
| OpenCode tool-use grades, 25 prompts | 16/25 | 14/25 | Expected consultation and forbidden-invocation rules |
| Runs invoking any gateway tool | 6/25 | 7/25 | Tool activation during the paired pilot |
| Scripted model-visible context estimate | 120,061 | 52,081 | Character-count proxy, not billed tokens |

![Figure 1. Retrieval, tool invocation and estimated context exposure](tool_retrieval_evaluation_figure.svg)

*Figure 1. The four panels compare different measurements. Offline retrieval was evaluated on 300 metadata-derived queries; tool-use behavior was graded in 25 paired OpenCode tasks; context exposure came from a scripted test with eight synthetic result payloads. The figure does not imply a causal relationship across these experiments.*

The context comparison reports **56.62% less estimated model-visible text**. All eight digest-and-prefix checks passed. The relevance audit found zero informative cases. The OpenCode grade difference amounts to two tasks, with no repeated-run uncertainty estimate. It does not demonstrate a general decline in agent performance, and the small difference cannot be attributed to the retrieval algorithm alone.

## 5. Interpretation

### Better retrieval needs a working activation path

The offline retriever was substantially better at ranking the expected capability for metadata-derived use queries. The OpenCode pilot identified a different limitation: the gateway was consulted in only six baseline and seven enhanced runs out of 25. In many cases where the grading rules expected consultation, the model never reached the retrieval step. A ranker can improve the order of candidates after a search; it cannot compel the host agent to initiate that search.

This is directly relevant to proposals for deferred MCP tools and skills that describe when agents should use them. Removing tool definitions from the active context can reduce exposure, but it can also make discovery dependent on the agent recognizing the need for an external capability. The mechanism and its activation behavior must be evaluated together. Existing model APIs already support deferred tool loading and context management [10, 11]; a custom gateway needs to demonstrate value beyond those native facilities.

### Smaller results need an evidence test

The result-projection experiment is promising within its narrow setting. It shows that a fixed-size view and a recoverable handle can avoid placing all 200 synthetic rows in the model-facing response. It does not test whether the omitted data would have changed an agent's conclusion. In the current payloads, even the full result lacks the relevance signal needed to make that assessment.

A useful next benchmark would plant a decisive fact deep in a realistic response and require the agent to retrieve it before answering. Success would require a correct final answer with exact evidence, not merely a digest match. Result handles would also need explicit authorization, isolation and lifecycle controls before use with real data.

### Token reductions do not yet establish lower engineering costs

The experiments do not measure invoices, prompt-cache behavior, error-correction workload or developer review time. They also do not test whether delegating file reading to another model beats deterministic navigation or native code search. Those are plausible optimization directions, not findings from this pilot.

For a coding agent, a credible cost comparison should fix the task set and acceptance tests, then measure the work required to produce verified changes: model and tool costs, latency, retries, review and repairs. A smaller context window may contribute to that result, but an agent that misses a required tool or loses decisive evidence can consume the savings through failed or repeated work.

## 6. Validity and implementation limits

The source and committed records support the numerical observations above, subject to several restrictions. The retrieval evaluation reuses metadata in its queries and index. The live comparison uses one model and one harness configuration, changes both discovery and result paths, and has only 25 paired tasks. The grading oracle evaluates tool-use events, not final answers. The complete raw model traces are not committed, which limits independent reconstruction of individual runs [3–7].

The gateway itself performs no provider-backed operations. Invocation arguments receive JSON parsing without full schema enforcement. Result handles live in a process-local store with expiry and eviction, without authenticated access control or tenant isolation. Neither the absence of destructive effects in this pilot nor a successful recovery digest constitutes a production-security result [1, 6].

The context result is a scripted estimate from repetitive synthetic data. Eight successful recovery checks establish byte correspondence for the tested cases; **none of those cases tested retention of task-relevant information**. No native Codex or Claude baseline, statistically powered repeated-run comparison, total billing analysis or coding-change correctness benchmark is available in this repository at the reviewed revision [8, 9].

I inspected the implementation and recorded outputs at the pinned revision. I did not independently reproduce the live runs or run an external security assessment.

## 7. What I would test next

I would start with tasks that have independently checkable final outcomes, including tasks that require external lookup and controls that must finish without one. The benchmark should separate changes to retrieval ranking, tool activation and result projection, rather than modifying several of them in one arm. It also needs repeated runs under a fixed model, tool inventory and permission configuration, alongside an unmodified native harness baseline.

For result projection, the next test needs realistic response structures with decisive facts deliberately placed outside the visible top rows. For coding tasks, the acceptance criterion should be a correct repository change under an independent test oracle. I would record token exposure, billing, latency, unnecessary tool attempts and repair effort as secondary measures. A simple deterministic lookup or concise availability hint should remain a baseline against which a more complicated control layer has to justify itself.

## 8. Conclusion

The repository documents a useful mismatch. Offline retrieval improved sharply for a controlled query set, while the subsequent OpenCode pilot did not record improved prescribed tool-use behavior. Gateway consultation remained uncommon. A separate synthetic experiment reduced estimated result-context exposure and verified byte recovery, without testing whether the compact view preserved facts needed for a decision.

The next question is whether these interventions improve **verified end-to-end outcomes** when tested independently against native harness behavior. Until then, the retrieval gain and context reduction are component-level results. They are worth pursuing, but neither is sufficient evidence that an AI coding agent completes correct work at lower total cost.

## References and reproducibility

**Repository and pinned revision:** [Binilts03/Public, commit `6ba9bfbe230dc21cea01ad9addbce580ae17ebca`](https://github.com/Binilts03/Public/tree/6ba9bfbe230dc21cea01ad9addbce580ae17ebca). Links below refer to that revision. The repository contains code and committed evaluation summaries, but not the complete raw traces from the paired model run.

[1] [MCP gateway implementation, `harness/gateway/server.py`](https://github.com/Binilts03/Public/blob/6ba9bfbe230dc21cea01ad9addbce580ae17ebca/harness/gateway/server.py).

[2] [Frozen catalog manifest, `corpus/corpus_manifest.json`](https://github.com/Binilts03/Public/blob/6ba9bfbe230dc21cea01ad9addbce580ae17ebca/corpus/corpus_manifest.json).

[3] [Offline retrieval evaluator, `evals/retrieval_eval.py`](https://github.com/Binilts03/Public/blob/6ba9bfbe230dc21cea01ad9addbce580ae17ebca/evals/retrieval_eval.py).

[4] [Recorded retrieval metrics, `evals/retrieval_eval.json`](https://github.com/Binilts03/Public/blob/6ba9bfbe230dc21cea01ad9addbce580ae17ebca/evals/retrieval_eval.json).

[5] [Paired runner and grader, `evals/e2e_paired.py`](https://github.com/Binilts03/Public/blob/6ba9bfbe230dc21cea01ad9addbce580ae17ebca/evals/e2e_paired.py).

[6] [Evaluation decision record, `docs/adr/0008-paired-e2e-and-mcp-timeout.md`](https://github.com/Binilts03/Public/blob/6ba9bfbe230dc21cea01ad9addbce580ae17ebca/docs/adr/0008-paired-e2e-and-mcp-timeout.md).

[7] [Paired grades, `evals/e2e_grades.json`](https://github.com/Binilts03/Public/blob/6ba9bfbe230dc21cea01ad9addbce580ae17ebca/evals/e2e_grades.json) and [grading expectations, `evals/e2e_golds.json`](https://github.com/Binilts03/Public/blob/6ba9bfbe230dc21cea01ad9addbce580ae17ebca/evals/e2e_golds.json).

[8] [Context evaluation script, `evals/result_auc_eval.py`](https://github.com/Binilts03/Public/blob/6ba9bfbe230dc21cea01ad9addbce580ae17ebca/evals/result_auc_eval.py).

[9] [Recorded context estimates, `evals/result_auc.json`](https://github.com/Binilts03/Public/blob/6ba9bfbe230dc21cea01ad9addbce580ae17ebca/evals/result_auc.json).

[10] [OpenAI tool-search documentation](https://developers.openai.com/api/docs/guides/tools-tool-search).

[11] [Anthropic tool-context documentation](https://platform.claude.com/docs/en/agents-and-tools/tool-use/manage-tool-context).