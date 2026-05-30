import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from database import DatabaseManager
from journal import TradeJournal
from execution_adapter import ExecutionAdapter
from broker_simulator import SimulatorBroker


class TestExecutionAdapter(unittest.TestCase):
    def test_record_evaluation_emits_events_and_writes_journal(self):
        td = tempfile.TemporaryDirectory()
        try:
            db_path = os.path.join(td.name, 'journal.db')
            csv_path = os.path.join(td.name, 'journal.csv')
            db = DatabaseManager(path=db_path)
            journal = TradeJournal(path=csv_path, db=db)

            journal_events = []
            analytics_events = []

            adapter = ExecutionAdapter(mode='simulator', journal=journal, analytics=None, research_repo=None,
                                       on_journal_event=lambda e: journal_events.append(e),
                                       on_analytics_event=lambda e: analytics_events.append(e))

            fake_candidate = {'candidate': {'symbol': 'AAPL', 'price': 100.0, 'volume': 1000, 'score': 1.5, 'timestamp': '2026-05-29T00:00:00Z'}, 'critic_decision': {'decision': 'approve'}, 'risk_allowed': True}
            class FakeStrategy:
                name = 'TestStrategy'
                version = '0.1'

            trade_id = adapter.record_evaluation(fake_candidate, 'run-1', FakeStrategy)
            self.assertIsNotNone(trade_id)
            self.assertTrue(len(journal_events) >= 1)
            self.assertTrue(len(analytics_events) >= 1)
        finally:
            try:
                db.close()
            except Exception:
                pass
            td.cleanup()

    def test_execute_order_simulator_creates_filled_trade(self):
        with tempfile.TemporaryDirectory() as td:
            db_path = os.path.join(td, 'journal.db')
            csv_path = os.path.join(td, 'journal.csv')
            db = DatabaseManager(path=db_path)
            journal = TradeJournal(path=csv_path, db=db)

            exec_events = []
            adapter = ExecutionAdapter(mode='simulator', journal=journal, broker=SimulatorBroker(),
                                       on_execution_event=lambda e: exec_events.append(e))

            out = adapter.execute_order('AAPL', 'buy', 1, price=10.0)
            self.assertEqual(out.get('status'), 'ok')
            self.assertTrue('order' in out)
            self.assertTrue(len(exec_events) >= 1)
            db.close()

    def test_execute_order_paper_mode_skips_execution(self):
        with tempfile.TemporaryDirectory() as td:
            db_path = os.path.join(td, 'journal.db')
            csv_path = os.path.join(td, 'journal.csv')
            db = DatabaseManager(path=db_path)
            journal = TradeJournal(path=csv_path, db=db)

            adapter = ExecutionAdapter(mode='paper', journal=journal)
            out = adapter.execute_order('AAPL', 'buy', 1, price=10.0)
            self.assertEqual(out.get('status'), 'skipped')
            self.assertIn('paper', out.get('reason', ''))
            db.close()

    def test_execute_order_replay_mode_skips_execution(self):
        with tempfile.TemporaryDirectory() as td:
            db_path = os.path.join(td, 'journal.db')
            csv_path = os.path.join(td, 'journal.csv')
            db = DatabaseManager(path=db_path)
            journal = TradeJournal(path=csv_path, db=db)

            adapter = ExecutionAdapter(mode='replay', journal=journal)
            out = adapter.execute_order('AAPL', 'sell', 1, price=10.0)
            self.assertEqual(out.get('status'), 'skipped')
            self.assertIn('replay', out.get('reason', ''))
            db.close()


if __name__ == '__main__':
    unittest.main()
