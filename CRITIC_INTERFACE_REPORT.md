# Critic Interface Report

**Date**: May 29, 2026

## Expected Inputs
- Candidate trade details: `symbol`, `strategy`, `strategy_version`, `score`, `market_context`, `run_id`.
- Risk metadata: `risk_result`, `order_result`, `duplicate_signal`, `duplicate_order`.
- Historical context: recent performance or similar symbol history.

## Expected Outputs
- Decision recommendation: `approve`, `reject`, `review`.
- Risk classification: `low`, `medium`, `high`.
- Suggested adjustments: parameter changes, strategy preference, or execution timing.

## Review process
1. Gather candidate trade and risk metadata.
2. Evaluate against historical outcomes and current strategy status.
3. Return a structured review object with metadata and recommendations.

## Validation process
- Verify input schema consistency.
- Confirm the critic's recommendation matches safety rules.
- Validate that a rejected trade is not executed in a paper-only run.
- Track critic decisions in the journal metadata for later evaluation.
