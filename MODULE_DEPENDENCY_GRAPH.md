# Module Dependency Graph

Generated from AST-based import scanning of Python repository files.

## analytics.py
- comparison_engine
- database

## broker.py
- config

## comparison_engine.py
- database

## critic_adapter.py
- database

## database.py
- config

## execution.py
- config

## journal.py
- config
- database

## journal_deprecated\__init__.py
- config
- database

## main.py
- critic_adapter
- journal
- orders
- risk
- risk_tracker
- scanner
- strategy
- strategy_registry

## market_stream.py
- config

## orchestrator.py
- analytics
- dashboard
- execution
- journal
- market_stream
- risk
- scoring

## positions.py
- traceback

## replay_engine.py
- database
- scoring

## risk_tracker.py
- database

## scanner.py
- config

## self_improve.py
- analytics
- scoring

## strategy.py
- __future__

## strategy_registry.py
- config

## tests\test_critic_adapter.py
- critic_adapter
- database

## tests\test_journal.py
- database
- journal

## tests\test_replay_engine.py
- database
- replay_engine

## tests\test_strategy_registry.py
- strategy
- strategy_registry
