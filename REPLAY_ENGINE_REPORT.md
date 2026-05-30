# Replay Engine Report

**Date**: May 29, 2026

## Overview
A new `ReplayEngine` (module: `replay_engine.py`) loads archived trades from the database, reconstructs candidate market context, and re-scores using the current scorer to compare past decisions with current logic.

## Capabilities
- Load trades from the `trades` table.
- Extract `market_context` with `price` and `volume` when available.
- Re-score trades with `scoring.score_candidates` and produce a `replay_comparison.json`.

## Limitations
- Requires `market_context.price` to be present for reliable re-scoring; otherwise the trade is skipped.
- Comparison is currently score-only; later work should compare simulated fills and PnL.
