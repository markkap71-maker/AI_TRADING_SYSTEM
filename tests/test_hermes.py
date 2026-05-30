import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from orchestrator import HermesOrchestrator
from strategy_registry import StrategyDefinition, StrategyRegistry
from database import DatabaseManager
from journal import TradeJournal
from reporting import ReportArchive
from research_storage import ResearchRepository
from critic_adapter import CriticAdapter
from risk_tracker import RiskTracker
from execution_adapter import ExecutionAdapter
from hermes import HermesAnalyzer


class TestHermesOrchestrator(unittest.TestCase):
    def _create_temp_orchestrator(self):
        temp_dir = tempfile.TemporaryDirectory()
        db_path = os.path.join(temp_dir.name, 'test_journal.db')
        journal_path = os.path.join(temp_dir.name, 'test_journal.csv')
        report_path = os.path.join(temp_dir.name, 'test_report_archive.json')
        research_path = os.path.join(temp_dir.name, 'test_research_repository.json')

        db = DatabaseManager(path=db_path)
        journal = TradeJournal(path=journal_path, db=db)
        hermes = HermesAnalyzer(db=db)
        hermes.report_archive = ReportArchive(path=report_path)
        hermes.research_repo = ResearchRepository(path=research_path)

        orchestrator = HermesOrchestrator()
        orchestrator.registry = StrategyRegistry()
        orchestrator.journal = journal
        orchestrator.risk_tracker = RiskTracker(db=db)
        orchestrator.critic = CriticAdapter(db=db)
        orchestrator.hermes = hermes
        orchestrator.experiments = hermes.experiments
        orchestrator.report_archive = hermes.report_archive
        orchestrator.research_repo = hermes.research_repo
        orchestrator.execution_adapter = ExecutionAdapter(
            mode='simulator',
            journal=journal,
            analytics=hermes.analytics,
            research_repo=orchestrator.research_repo,
            on_journal_event=orchestrator._handle_journal_event,
            on_execution_event=orchestrator._handle_execution_event,
            on_analytics_event=orchestrator._handle_analytics_event,
        )
        return orchestrator, temp_dir, db

    def test_run_cycle_generates_report_without_execution(self):
        orchestrator = HermesOrchestrator()
        orchestrator.registry.definitions = [
            StrategyDefinition(
                name='OpeningMomentum',
                version='1.0',
                description='Test strategy',
                parameters={'min_price': 5, 'min_volume': 500000},
                status='active',
            )
        ]

        result = orchestrator.run_cycle()
        self.assertIn('report_id', result)
        self.assertIn('report', result)
        self.assertIn('analytics_summary', result['report'])
        self.assertEqual(result['report']['strategy'], 'OpeningMomentum')

    def test_collect_critic_reviews_and_experiments(self):
        orchestrator = HermesOrchestrator()
        orchestrator.registry.definitions = [
            StrategyDefinition(
                name='OpeningMomentum',
                version='1.0',
                description='Test strategy',
                parameters={'min_price': 5, 'min_volume': 500000},
                status='active',
            )
        ]
        summary = orchestrator.collect_experiment_results_summary()
        self.assertIsInstance(summary, dict)
        self.assertIn('count', summary)

    def test_run_cycle_records_evaluation_and_simulation(self):
        orchestrator, temp_dir, db = self._create_temp_orchestrator()
        orchestrator.registry.definitions = [
            StrategyDefinition(
                name='OpeningMomentum',
                version='1.0',
                description='Test strategy',
                parameters={'min_price': 5, 'min_volume': 500000},
                status='active',
            )
        ]

        result = orchestrator.run_cycle()
        self.assertIn('report_id', result)
        report = result['report']
        self.assertGreater(len(report.get('evaluation_entries', [])), 0)
        self.assertIn('execution_results', report)
        self.assertIsInstance(report['execution_results'], list)
        self.assertTrue(any(item.get('status') in ('ok', 'skipped') for item in report['execution_results']))
        self.assertIn('lifecycle', report)
        db.close()
        temp_dir.cleanup()

    def test_run_cycle_returns_error_when_no_active_strategy(self):
        orchestrator, temp_dir, db = self._create_temp_orchestrator()
        orchestrator.registry.definitions = []

        result = orchestrator.run_cycle()
        self.assertIn('error', result)
        self.assertEqual(result['error'], 'no active strategy')
        db.close()
        temp_dir.cleanup()

    def test_orchestrator_uses_execution_adapter_for_evaluation(self):
        orchestrator = HermesOrchestrator()
        orchestrator.registry.definitions = [
            StrategyDefinition(
                name='OpeningMomentum',
                version='1.0',
                description='Test strategy',
                parameters={'min_price': 5, 'min_volume': 500000},
                status='active',
            )
        ]

        recorded = []
        class DummyAdapter:
            def record_evaluation(self, item, run_id, strategy):
                recorded.append((item, run_id, strategy))
                return 'dummy-trade-id'

        orchestrator.execution_adapter = DummyAdapter()
        result = orchestrator.run_cycle()
        self.assertTrue(recorded)
        self.assertIn('report_id', result)


if __name__ == '__main__':
    unittest.main()
