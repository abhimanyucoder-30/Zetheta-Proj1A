# ARA-1: Autonomous Financial Research Agent

ARA-1 is a compact autonomous financial research agent for Project 1A. It implements a hybrid Plan-and-Execute workflow, a 12-tool registry, three-layer memory, multi-source synthesis, fallback chains, and an evaluation framework with 22 metrics.

The project runs offline using deterministic financial fixtures so reviewers can reproduce behavior without paid API keys. The tool boundaries are designed so live SEC EDGAR, search, transcript, and financial APIs can replace the offline handlers later.

## Quick Start

```bash
python3 -m pytest
python3 main.py "Create a comprehensive profile of Microsoft Corporation"
python3 generate_deliverables.py
```

Challenge reports are written to `results/`.

## Architecture

- `agent/`: query analysis, disambiguation, planning, execution, error handling, and circuit breaking.
- `tools/`: OpenAI-style tool registry plus 12 tool implementations.
- `memory/`: short-term context, local vector-like long-term memory, and episodic strategy memory.
- `synthesis/`: source reliability, conflict resolution, and narrative construction.
- `evaluation/`: automated quality metrics and dashboard generation.
- `docs/`: architecture notes, trace gallery, and optimization log.

## Tool Registry

The registry includes `sec_filing_search`, `web_search`, `earnings_transcript`, `financial_data_api`, `news_sentiment`, `vector_db_search`, `vector_db_store`, `company_profile`, `peer_comparison`, `report_generator`, `fact_checker`, and `calculation_engine`.

## AI Assistance Disclosure

AI assistance was used to accelerate implementation planning, code drafting, and documentation. The architecture is intentionally transparent and inspectable: every module is small, deterministic tests are included, and generated reports disclose assumptions and source registers.

## Personalization Before Submission

Update `.zetheta-project.json` with your name, email, OAuth login, repository URL, and actual submission timestamp. Replace offline fixtures with live APIs if you want stronger real-world evidence in the final demo.
