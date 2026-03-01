# Best Open-Source Autonomous AI Agent Systems on GitHub in 2026

## Executive summary

Across the open-source “autonomous agent” ecosystem on entity["company","GitHub","code hosting platform"], the most practically usable systems in 2026 cluster into three stacks: (a) **full “agent platform” runtimes** (sandboxed execution + web/terminal/file tools + long-running loops), (b) **multi-agent orchestration systems** (planner/orchestrator coordinating specialized agents), and (c) **agent/workflow frameworks** (durable state + memory + tooling primitives that you assemble into an autonomy loop). citeturn25view0turn13view0turn24view0turn5view1turn22view1

Based on your strict PRIMARY REQUIREMENTS (goal-driven; autonomous planning/execution; continuous loop; memory; tool access; goal decomposition; maintained/stable; Linux-local; no mandatory distributed infra) and SECONDARY PREFERENCES (Python-first, strong docs, modularity, multi-LLM providers, reflection/self-correction), the strongest options *as of February 2026* are:

**Top 5 (recommended ranking)**  
1) **OpenHands** — highest “Devin-like” autonomy for software tasks; strong sandbox + long-running operation + multi-LLM integration; very active (release 1.3.0 on 2026-02-02). citeturn25view0turn15view2turn14search11turn15view1  
2) **Magentic-UI** — best “web agent with guardrails” for real-world browsing + code execution + file analysis, with plan learning/memory and long-running monitoring workflows; easy local launch (pip + Docker); actively released (0.1.6 on 2025-11-29). citeturn13view0  
3) **Magentic-One (AutoGen AgentChat)** — strongest research-backed generalist multi-agent orchestrator with an explicit outer/inner loop (plan → delegate → progress ledger → replan), plus WebSurfer/FileSurfer/Terminal tools; straightforward install via pip + Playwright. citeturn24view0turn14search1turn9view1  
4) **LangGraph** — best foundation for durable, resumable long-running agent loops with explicit memory (short + long-term) and checkpointing; extremely active (release on 2026-02-14). citeturn22view0turn22view1turn26view1turn5view1  
5) **CrewAI** — best “multi-agent production automation” experience for teams and task DAGs (sequential/hierarchical), with built-in memory modes and strong docs; actively released (1.9.3 on 2026-01-30). citeturn23view2turn23view0turn26view2turn23view1  

Notably, the original **OpenDevin** project name is now archived and redirects to OpenHands, so “OpenDevin-like” evaluation should focus on OpenHands itself. citeturn6search0turn6search1

## Methodology and strict criteria

This review prioritized repositories and official docs/papers in the order you requested: (1) GitHub repos (README, releases, install docs), (2) general web discovery (equivalent of a entity["company","Google","search engine company"]-driven sweep), then (3) official project sites, official documentation, and original papers/technical reports, especially where they substantiate autonomy-loop design, memory mechanisms, and tool access. citeturn25view0turn23view2turn22view0turn14search11turn14search1  

### Primary requirements operationalization

A project was considered **in-scope** only if the sources supported all of the following:

**Goal-driven + decomposition**: accepts an objective/task and breaks it into subtasks (explicit planner/orchestrator or structured tasks/process). citeturn24view0turn23view2turn14search11  
**Autonomous planning/execution + loop**: clearly implements an iterative loop (outer/inner loop, step-by-step execution, durable long-running graph, or agent “react” cycle). citeturn24view0turn22view1turn23view0turn17search33  
**Memory**: documented short-term state + at least one durable/persistent memory mechanism (conversation persistence, checkpointing/stores, “plan learning,” or explicit memory modules). citeturn15view2turn22view0turn23view2turn13view0turn17search1  
**Tools**: at minimum supports calling tools that touch real environments (files, terminal/code execution, browser/web, APIs), not only “tool calling” in abstract. citeturn15view2turn24view0turn13view0turn23view0turn20search8  
**Maintained/stable**: evidence via recent releases/commits or explicit “maintained for patches.” citeturn25view0turn26view1turn26view2turn7view1  
**Linux-local runnable**: installation instructions allow running locally on Linux without mandatory distributed infra (Docker acceptable; cloud optional). citeturn15view2turn13view0turn24view0turn5view1turn23view1  

Systems that were *only* prompt collections, single-script demos without a loop, or clearly abandoned were excluded. Where a popular brand is **not fully open-source**, it is called out explicitly and not included in the ranked Top 5.

### Reference architecture lens used for comparisons

```mermaid
flowchart LR
  U[Goal / Task] --> P[Planner / Orchestrator]
  P -->|decompose| S[Subtasks]
  P --> T[Tool Router]
  T --> E[Executors: browser / terminal / files / APIs]
  E --> M[Memory: state + persistence]
  M --> P
  P --> R[Reflection / self-correction]
  R --> P
```

This is a conceptual composite distilled from systems that document explicit orchestration loops + tool delegation + memory/persistence (e.g., Magentic-One’s outer/inner loop + delegated web/file/terminal agents, and LangGraph’s durable state + memory stores). citeturn24view0turn22view0turn22view1turn14search1  

## Top recommendations

image_group{"layout":"carousel","aspect_ratio":"16:9","query":["OpenHands OpenDevin open source AI software engineer agent UI screenshot","Magentic-UI human-centered web agent screenshot","Magentic-One AutoGen architecture diagram","CrewAI multi-agent framework diagram","LangGraph stateful agent memory checkpoint diagram"],"num_per_query":1}

### Ranked top 5 and why they win

**OpenHands (Rank 1)** wins when you need a “Devin-like” autonomous software agent with a sandboxed runtime, web browsing, command execution, and persistent state—i.e., the closest thing to a locally runnable autonomous SWE agent platform with strong community momentum and frequent releases. citeturn25view0turn15view2turn14search11turn14search0  

**Magentic-UI (Rank 2)** is the strongest choice for **web tasks that are genuinely interactive**, because it emphasizes safety + transparency: reveals plans, can require approval for sensitive actions, supports code execution (via Docker), and stores/retrieves learned plans. It also explicitly targets monitoring tasks that can run for minutes-to-days (“Tell me When”). citeturn13view0  

**Magentic-One (Rank 3)** is the most clearly documented **research-style autonomous multi-agent loop** with planning, progress tracking, and replanning; it has specialized agents for browser, file navigation, coding, and terminal execution. It is ideal when you want a well-specified planner/orchestrator structure rather than a monolithic agent. citeturn24view0turn14search1turn9view1  

**LangGraph (Rank 4)** excels as a “reliability layer” for agents: durable execution, checkpointing, resumability, and explicit memory (short-term and long-term stores). It’s often the best choice when your goal is to build a production-grade autonomous loop with observability and replay, not to adopt a fixed agent product. citeturn22view1turn22view0turn26view1turn5view1  

**CrewAI (Rank 5)** is the most ergonomic “build multi-agent automations quickly” stack, with built-in memory modes and clear process models (sequential or hierarchical with a manager agent that plans/delegates/validates). It’s typically the fastest path to real workflows that call tools and persist state, especially in Python. citeturn23view2turn23view0turn26view2turn23view1  

## Detailed project entries

Below are **in-scope** systems that meet your PRIMARY REQUIREMENTS, followed by **contextual** notes about popular-but-nonconforming projects.

### OpenHands

**Project name:** OpenHands  
**GitHub:** `https://github.com/OpenHands/OpenHands` citeturn25view0  
**Short description:** Open platform for software-development agents (formerly OpenDevin) that can operate like a developer: code changes, command execution, web browsing, API calls, and sandboxed execution. citeturn6search0turn14search11turn15view2  

**Autonomy level:** **Very high** (Devin-like for SWE tasks; long-running agent sessions and headless/CLI modes). citeturn15view2turn14search11  
**Ease of use:** **Medium** (Docker required; “uv tool install openhands” recommended; local GUI/CLI supported). citeturn15view2  

**Installation steps summary (Linux, local):**  
Install Docker; install via `uv tool install openhands --python 3.12`; launch via `openhands serve` or run using Docker directly as documented. citeturn15view2turn25view0  

**Required dependencies:** Docker; Linux (tested with Ubuntu 22.04); for dev-mode: Python 3.12, Node.js ≥22, Poetry, and OS build deps. citeturn15view2turn15view1  

**Can run fully autonomous:** **Yes** (can execute multi-step tasks end-to-end; also supports pausing/resuming and human oversight modes). citeturn15view3turn15view2turn14search11  
**Supports tools and memory:** **Yes** — tools include sandboxed execution and web/command/file operations; memory includes persisted conversation history (noted in migration guidance and home directory state). citeturn15view2turn14search0  

**Recommended use cases:** SWE-Bench style issue resolution, repo-level refactors, “agent-in-a-sandbox” workflows, long-running coding tasks requiring iterative execution and environment interaction. citeturn14search11turn14search0turn15view2  

**Comparison with similar projects:**  
Compared to Magentic-One, OpenHands is more of an end-to-end “agent platform” with a first-class sandbox/runtime and UI/CLI modes, while Magentic-One is a multi-agent orchestration pattern you embed in your own Python app. citeturn15view2turn24view0turn14search11  
Compared to AutoGPT-like “continuous agents,” OpenHands is more SWE-execution oriented and is explicitly positioned as an OpenDevin successor with a research + community footprint. citeturn6search0turn14search11  

**Recommendation ranking:** **Top 5 — Rank 1**. citeturn25view0turn15view2  

### Magentic-UI

**Project name:** Magentic-UI  
**GitHub:** `https://github.com/microsoft/magentic-ui` citeturn13view0  
**Short description:** Human-centered web/coding agent UI built using AutoGen; shows its plan, supports co-tasking, action guards, file upload, MCP agents, and long-running monitoring (“Tell me When”). citeturn13view0  

**Autonomy level:** **High** (can execute complex web + coding tasks autonomously, but intentionally supports approvals for sensitive actions). citeturn13view0  
**Ease of use:** **Easy** (pip install + Docker; GHCR images reduce build friction). citeturn13view0  

**Installation steps summary (Linux, local):**  
Create venv; `pip install magentic-ui`; set `OPENAI_API_KEY`; run `magentic-ui --port 8081` (Docker required for full code execution; optional “without Docker” mode disables code execution). citeturn13view0turn26view0  

**Required dependencies:** Python 3.10+; Docker (engine/desktop); optional extras for Azure/Ollama and model configs. citeturn13view0  

**Can run fully autonomous:** **Partially/Configurable** — supports autonomous execution and long-running workflows, but may require user approval for guarded actions (by design). citeturn13view0  
**Supports tools and memory:** **Yes** — browsing and web actions, code execution via Docker, file analysis/upload; “Plan Learning and Retrieval” explicitly stores and retrieves plans from previous runs. citeturn13view0  

**Recommended use cases:** Real-world web workflows (forms, deep navigation), web+code hybrid tasks (scrape → analyze → plot), long-running monitoring/automation that benefits from human-in-loop controls. citeturn13view0  

**Comparison with similar projects:**  
Compared to OpenHands, Magentic-UI prioritizes *transparent/controllable* browsing and guarded actions; OpenHands prioritizes SWE sandbox execution and codebase manipulation. citeturn13view0turn15view2  
Compared to Agent-style frameworks (LangGraph/CrewAI), Magentic-UI ships an integrated UI + agent runtime rather than a “bring your own loop” library. citeturn13view0turn22view1turn23view1  

**Recommendation ranking:** **Top 5 — Rank 2**. citeturn13view0  

### AutoGen with Magentic-One (AgentChat)

**Project name:** AutoGen (Magentic-One via AgentChat)  
**GitHub:** `https://github.com/microsoft/autogen` citeturn24view0turn8search1  
**Short description:** Programmable multi-agent framework; Magentic-One is a generalist multi-agent system with an Orchestrator that plans, tracks progress, and replans; delegates to WebSurfer/FileSurfer/Coder/Terminal agents for execution. citeturn24view0turn14search1turn9view1  

**Autonomy level:** **High** (explicit outer/inner loop for planning + progress ledgers; can adapt if progress stalls). citeturn24view0turn14search1  
**Ease of use:** **Medium** (pip install + Playwright deps; you embed/run from Python). citeturn24view0  

**Installation steps summary (Linux, local):**  
`pip install "autogen-agentchat" "autogen-ext[magentic-one,openai]"` then install browser deps via `playwright install --with-deps chromium`; run examples using MagenticOneGroupChat/MagenticOne helper. citeturn24view0turn9view1  

**Required dependencies:** Python; Playwright/Chromium for MultimodalWebSurfer; optional Docker isolation recommended for safety; model client (OpenAI/Azure/etc). citeturn24view0turn7view1  

**Can run fully autonomous:** **Yes (with strong safety caveats)** — designed for autonomous operation in the “digital world designed for humans,” with recommended containerization and monitoring. citeturn24view0turn14search1  
**Supports tools and memory:** **Yes** — explicit tool-agents (browser, files, terminal, code execution) and stateful ledgers; AutoGen also has broader “managing state” and “memory/RAG” guidance in the AgentChat docs. citeturn24view0turn14search1  

**Recommended use cases:** Generalist web+file tasks, research-style experiments in orchestrated autonomy, building your own Devin-like multi-agent planner, benchmarking/agent research. citeturn14search1turn24view0  

**Comparison with similar projects:**  
Compared to Magentic-UI, Magentic-One is more “library-first” and autonomy-heavy; Magentic-UI adds an opinionated UX layer (co-planning, action guards, plan gallery). citeturn24view0turn13view0  
Compared to LangGraph, Magentic-One offers a concrete orchestrator/agent team architecture, whereas LangGraph provides durable execution + memory primitives for *any* architecture you define. citeturn24view0turn22view1  

**Recommendation ranking:** **Top 5 — Rank 3**. citeturn24view0turn14search1  

### LangGraph

**Project name:** LangGraph  
**GitHub:** `https://github.com/langchain-ai/langgraph` citeturn5view1  
**Short description:** Low-level orchestration framework for long-running, stateful agents/workflows with durable execution and comprehensive memory; supports persistence via checkpointers/threads and long-term stores. citeturn5view1turn22view1turn22view0  

**Autonomy level:** **High (builder-dependent)** — LangGraph itself is a framework; autonomy depends on the agent graph you implement, but it explicitly targets long-running stateful agents and durable execution. citeturn5view1turn22view2  
**Ease of use:** **Medium** (pip install is easy; designing robust graphs takes expertise). citeturn5view1turn22view1  

**Installation steps summary (Linux, local):**  
Install: `pip install -U langgraph`; add a checkpointer/store for persistence and build a StateGraph/agent workflow; run locally. citeturn5view1turn22view1  

**Required dependencies:** Python; optional persistent backends (e.g., Postgres/Redis) depending on chosen checkpointer/store implementation; no required distributed infra. citeturn22view1turn22view0  

**Can run fully autonomous:** **Yes** (you can implement a continuous loop/long-running workflow; durable execution modes govern checkpointing for long-running graphs). citeturn22view2turn22view1  
**Supports tools and memory:** **Yes** — memory explicitly defined as short-term (thread-scoped) and long-term (cross-session) with persistence to a database through checkpointers; tools can be integrated as nodes/tasks (including side-effecting operations like API calls). citeturn22view0turn22view2turn22view1  

**Recommended use cases:** Production agent runtimes requiring resumability, strict state control, auditability/replay, and robust long-running execution; advanced agentic pipelines where “autonomy reliability” matters more than a prebuilt UI. citeturn22view1turn22view2turn22view0  

**Comparison with similar projects:**  
Compared to CrewAI, LangGraph is lower-level and more explicit (state machines/graphs) whereas CrewAI emphasizes developer ergonomics for agents/crews/processes. citeturn22view1turn23view1  
Compared to OpenHands/Magentic-UI, LangGraph generally won’t ship a turnkey sandboxed SWE/web agent; it’s the substrate you can use to implement those loops with stronger durability and memory semantics. citeturn22view1turn15view2turn13view0  

**Recommendation ranking:** **Top 5 — Rank 4**. citeturn26view1turn22view1  

### CrewAI

**Project name:** CrewAI  
**GitHub:** `https://github.com/crewAIInc/crewAI` citeturn26view2  
**Short description:** Python-first multi-agent orchestration for building “crews” and “flows,” supporting sequential and hierarchical processes, tool integration (including MCP), and multiple memory types. citeturn23view1turn23view2turn23view0  

**Autonomy level:** **High** (hierarchical mode includes a manager agent that plans, delegates, and validates; sequential mode yields controlled decomposition across tasks). citeturn23view2turn23view0  
**Ease of use:** **Easy** (high-level abstractions; well-organized docs; quickstart patterns). citeturn23view1  

**Installation steps summary (Linux, local):**  
Install via their documented local dev loop (docs emphasize local installation via uv and configuration of API keys); define agents + tasks; choose process (sequential/hierarchical); kickoff crews; optionally use flows for long-running resumable workflows. citeturn23view1turn23view0  

**Required dependencies:** Python; model provider credentials; optional external integrations; no required distributed infra for local runs. citeturn23view1turn23view0  

**Can run fully autonomous:** **Yes** for bounded workflows (runs can be long-running and resumable via flows; hierarchical manager can dynamically allocate tasks). citeturn23view1turn23view2turn23view0  
**Supports tools and memory:** **Yes** — memory can be enabled (`memory=True`) and documented memory types include short-term, long-term, entity, and contextual; tools are first-class across processes. citeturn23view0turn23view2  

**Recommended use cases:** Multi-agent business workflows, research/report pipelines, integration-heavy automations (web + files + APIs), teams that need a clear abstraction layer and quick iteration. citeturn23view1turn23view0turn23view2  

**Comparison with similar projects:**  
Compared to LangGraph, CrewAI is higher-level and faster to adopt, but less explicit about low-level durability semantics than a checkpointer-based graph model. citeturn23view1turn22view1  
Compared to Magentic-One, CrewAI’s “manager agent” structure resembles orchestration but is more product/workflow oriented than the research-ledger architecture of Magentic-One. citeturn23view2turn24view0  

**Recommendation ranking:** **Top 5 — Rank 5**. citeturn26view2turn23view2  

### Microsoft Agent Framework

**Project name:** Microsoft Agent Framework  
**GitHub:** `https://github.com/microsoft/agent-framework` citeturn7view1  
**Short description:** Official framework for building/orchestrating agents and multi-agent workflows in Python and .NET, emphasizing graph workflows, checkpointing, human-in-loop, time-travel, middleware, observability, and multi-provider support. citeturn7view1  

**Autonomy level:** **Medium (framework)** — enables complex workflows; autonomy loop is something you implement using its workflow/agent primitives rather than a single built-in “autonomous agent product.” citeturn7view1  
**Ease of use:** **Medium** (pre-release pip; broad scope; strong docs on Microsoft Learn). citeturn7view1  

**Installation steps summary (Linux, local):**  
Python: `pip install agent-framework --pre`; use samples/tutorials to build agents/workflows; optionally use DevUI for development. citeturn7view1turn6search25  

**Required dependencies:** Python / .NET, depending on stack; optional telemetry (OpenTelemetry) and provider credentials; no mandatory distributed infra. citeturn7view1turn6search14  

**Can run fully autonomous:** **Yes (when you implement an autonomy loop/workflow)** — best viewed as orchestration substrate analogous to a “workflow-first” agent runtime. citeturn7view1  
**Supports tools and memory:** **Yes (workflow state + checkpointing/time-travel + provider/tool samples)** — highlights include “graph-based workflows” with checkpointing and time-travel features. citeturn7view1  

**Recommended use cases:** Enterprise-grade agent orchestration (Python/.NET), teams migrating from earlier orchestrators, systems requiring middleware and built-in observability patterns, and workflow-centric multi-agent apps. citeturn7view1turn6search14turn6search17  

**Comparison with similar projects:**  
Compared to AutoGen, Agent Framework is positioned as the forward-looking official framework while AutoGen is described as being maintained mainly for bug fixes/security patches; choosing Agent Framework usually makes sense for new larger builds. citeturn4view1turn7view1  
Compared to LangGraph, Agent Framework is an end-to-end framework with DevUI and Microsoft Learn docs, whereas LangGraph is a LangChain ecosystem component focused on durable graph execution and memory semantics. citeturn7view1turn22view1turn5view1  

**Recommendation ranking:** **Not in Top 5** (strong contender if you want a Microsoft-first Python/.NET workflow substrate; less “turnkey autonomous agent” than OpenHands/Magentic-UI). citeturn7view1turn15view2turn13view0  

### MetaGPT

**Project name:** MetaGPT  
**GitHub:** `https://github.com/geekan/MetaGPT` citeturn16view0  
**Short description:** Multi-agent framework that models a “software company” (PM/architect/engineer roles with SOPs) and can output structured software artifacts (requirements → APIs → code) from a single requirement. citeturn16view0  

**Autonomy level:** **High** (role-based multi-agent SOP execution with a cyclical think/action pattern described in docs; can generate multi-step work products). citeturn16view0turn17search33turn17search6  
**Ease of use:** **Medium** (Python env constraints; requires Node + pnpm for full use; uses config and workspace outputs). citeturn16view0turn17search21  

**Installation steps summary (Linux, local):**  
Install with `pip install --upgrade metagpt`; initialize config (`metagpt --init-config`) and set LLM provider keys; run via CLI (e.g., create a repo in `./workspace`). citeturn16view0turn17search21  

**Required dependencies:** Python 3.9+ (and per README guidance “less than 3.12” in some versions); Node + pnpm; model provider credentials; optional tools for roles (e.g., researcher/web). citeturn16view0turn17search21  

**Can run fully autonomous:** **Yes (bounded to the SOP workflow)** — it will autonomously produce artifacts/repos from a requirement; continuous uptime/daemon-style loop is possible but not the core product framing. citeturn16view0turn17search33turn17search9  
**Supports tools and memory:** **Yes** — MetaGPT docs explicitly cover memories and how to add/retrieve them; configuration includes memory parameters (e.g., short-term capacity `memory_k` and long-term retrieval). citeturn17search1turn17search30turn17search17  

**Recommended use cases:** SOP-driven software generation, structured doc + code production pipelines, multi-agent experimentation with explicit roles, research on agent workflow generation. citeturn16view0turn17search9  

**Comparison with similar projects:**  
Compared to OpenHands, MetaGPT is more “artifact generation via orchestrated roles” than “agent in an interactive sandboxed dev environment.” citeturn16view0turn15view2  
Compared to CrewAI, MetaGPT is more opinionated around the “software company SOP” metaphor, while CrewAI is a more general multi-agent orchestration toolkit for arbitrary workflows and integrations. citeturn16view0turn23view1  

**Recommendation ranking:** **Not in Top 5** (excellent for SOP-style multi-agent software production; less general-purpose autonomous tooling breadth than Magentic-One/OpenHands for interactive web+terminal work). citeturn16view0turn24view0turn15view2  

### Letta

**Project name:** Letta (formerly MemGPT)  
**GitHub:** `https://github.com/letta-ai/letta` citeturn20search1turn21view0  
**Short description:** Platform for “stateful agents” with advanced long-term memory (“memory blocks”), with a CLI path (Letta Code) and an API/SDK path; supports tool calling and memory management at the harness layer. citeturn21view0turn20search8  

**Autonomy level:** **High** (stateful, memory-first agent harness; supports programmatic tool calling enabling agents to generate workflows, including loops over tool results). citeturn20search8turn21view0  
**Ease of use:** **Easy** for CLI users (Node-based Letta Code), **Medium** if you self-integrate via API/SDK with custom tools and memory schemas. citeturn21view0  

**Installation steps summary (Linux, local):**  
Install Letta Code CLI: `npm install -g @letta-ai/letta-code`; run `letta` to launch a memory-enabled agent in your terminal; API users install `letta-client` (Python) or `@letta-ai/letta-client` (Node). citeturn21view0  

**Required dependencies:** Node.js 18+ for Letta Code CLI; Python packages for SDK usage; (often) an API key for hosted usage depending on the chosen mode. citeturn21view0  

**Can run fully autonomous:** **Yes** (agents can run tool-driven workflows; programmatic tool calling enables tool-chaining in generated scripts). citeturn20search8turn21view0  
**Supports tools and memory:** **Yes** — memory blocks are first-class; tool calling includes MCP tools and built-in tools (including filesystem/utility tools) referenced in Letta’s tool-calling update; downstream apps built on Letta Code explicitly cite local tool execution (read files/search code/run commands). citeturn20search8turn20search4turn21view0  

**Recommended use cases:** Long-lived assistants that must remember across sessions, research assistants with evolving memory profiles, agents that need explicit memory control and tool-augmented workflows, “agent OS” experiments. citeturn21view0turn20search8  

**Comparison with similar projects:**  
Compared to LangGraph, Letta is more “agent product + memory architecture,” while LangGraph is a general durable execution/memory substrate you design around. citeturn21view0turn22view1turn22view0  
Compared to CrewAI, Letta’s differentiator is deep, explicit memory management and statefulness at the harness layer rather than task/process orchestration as the primary abstraction. citeturn21view0turn23view1turn20search8  

**Recommendation ranking:** **Not in Top 5** (highly recommended if “persistent memory is the product”; less aligned with Devin-like “sandboxed SWE agent platform” than OpenHands). citeturn21view0turn15view2turn20search8  

### Context note: AutoGPT is not strictly open-source

**AutoGPT Platform** is explicitly promoted as a platform for “continuous AI agents,” and recent releases exist (Feb 2026). However, the repo contains mixed licensing with a “Polyform Shield” license for parts of the platform, which is not OSI-open-source; therefore it is **not ranked** under a strict “open-source only” filter. citeturn2view1turn18view1turn17search2  

## Comparison tables and analysis

### High-level feature matrix

| Project | Type | Autonomy | Continuous/loop | Memory | Tools (browser / terminal / files / APIs) | Linux-local install | Maintenance signal (evidence) |
|---|---|---|---|---|---|---|---|
| OpenHands | Agent platform (SWE runtime) | Very high | Yes | Yes | Yes | Medium | Release 1.3.0 on 2026-02-02 |
| Magentic-UI | Agent UI + runtime | High | Yes | Yes | Yes | Easy | Release 0.1.6 on 2025-11-29 |
| Magentic-One (AutoGen) | Multi-agent orchestrator | High | Yes | Yes (state/ledgers) | Yes | Medium | Documented as current AgentChat team |
| LangGraph | Agent/workflow framework | High (builder-dependent) | Yes | Yes | Yes (via nodes/tools) | Medium | Release langgraph-sdk==0.3.6 on 2026-02-14 |
| CrewAI | Multi-agent orchestration | High | Yes (flows) | Yes | Yes | Easy | Release 1.9.3 on 2026-01-30 |
| Microsoft Agent Framework | Agent/workflow framework | Medium | Yes (workflows) | Yes (checkpointing) | Yes (via providers/tools) | Medium | Active repo; pre-release pip; recent updates |
| MetaGPT | SOP multi-agent “software company” | High | Yes (agent react cycle) | Yes | Yes | Medium | Docs/news active; commit recency not fully verified here |
| Letta | Stateful memory-first agent platform | High | Yes | Yes (core) | Yes | Easy/Medium | Commits visible through 2025-11-29 |

This table is derived from official READMEs/docs/papers describing autonomy loops, memory semantics, tool surfaces, installation requirements, and release/commit signals. citeturn25view0turn15view2turn13view0turn24view0turn22view0turn22view1turn26view1turn26view2turn7view1turn16view0turn21view0turn27view0  

### Practical selection guidance

If your “north star” is **Devin-like SWE autonomy** with sandbox execution, start with **OpenHands**. It is explicitly positioned as OpenDevin’s successor and has an active release cadence. citeturn6search0turn25view0turn15view2turn14search11  

If you need **web automation with strong controllability** (plan visibility, approvals, monitoring loops), pick **Magentic-UI**. It is designed around human-in-loop control while still enabling autonomous browsing/code execution and plan memory. citeturn13view0  

If you want a **research-grade, explicit multi-agent orchestrator** you can embed and modify (outer/inner plan loops, tool delegation), pick **Magentic-One**. citeturn24view0turn14search1  

If you’re building a **production runtime** where “agent correctness over time” matters (durability, resumability, replay), use **LangGraph** as the backbone. citeturn22view1turn22view0turn22view2  

If you need to ship **multi-agent business workflows quickly** (clear task decomposition, hierarchical manager, memory toggles), use **CrewAI**. citeturn23view2turn23view0turn23view1  

## Assumptions and missing details

Because the scope is “best open-source options on GitHub *as of 2026*,” “maintained” was assessed using **visible release dates/commit pages** where available, plus explicit maintainer statements in official docs. Where a repository’s recent commit activity could not be reliably fetched (e.g., MetaGPT commits page returned an error during collection), maintenance recency is marked **unspecified** rather than inferred. citeturn27view1turn16view0turn17search21  

Unstated assumptions that remain **unspecified** unless you want them pinned down more tightly:
- Whether “memory” must be strictly **cross-run durable memory** vs “within-run state + optional persistence.” This report accepts durable memory *or* explicit persistence/checkpointing/plan learning as satisfying the requirement, because that is how leading systems document memory in practice (e.g., LangGraph threads/stores; Magentic-UI plan gallery; CrewAI long-term memory; OpenHands persisted conversation history). citeturn22view0turn13view0turn23view2turn15view2  
- Whether “fully autonomous” must mean “no approvals ever.” Some top systems deliberately include approval gates for sensitive operations (Magentic-UI; Magentic-One approval function example), so autonomy is treated as **configurable** rather than binary. citeturn13view0turn24view0