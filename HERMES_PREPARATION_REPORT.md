# Hermes Preparation Report

**Date**: May 29, 2026

## Proposed Hermes architecture

```
Hermes
↓
Strategy Agents
↓
Critic Agent
↓
Risk Engine
↓
Execution Engine
↓
Journal
↓
Analytics
```

## Interface design notes
- Hermes: orchestration layer that selects strategies, schedules runs, and collects feedback.
- Strategy Agents: produce trade decisions, signals, and parameter metadata.
- Critic Agent: evaluates candidate decisions, risk exposure, and performance before execution.
- Risk Engine: enforces duplicate/opportunity rules, max orders per run, and strategy restrictions.
- Execution Engine: issues paper orders only and records order metadata.
- Journal: stores archival trade records and market context.
- Analytics: computes historical metrics and comparison reports.

## Current implementation status
- Journal and analytics infrastructure exists.
- Hermes is intentionally not implemented.
- Critic interface is documented separately.
