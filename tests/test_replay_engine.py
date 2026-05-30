import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from database import DatabaseManager
from replay_engine import ReplayEngine


class TestReplayEngine(unittest.TestCase):
    def test_compare_with_scorer_generates_report(self):
        with tempfile.TemporaryDirectory() as tempdir:
            db_path = os.path.join(tempdir, 'journal.db')
            db = DatabaseManager(path=db_path)
            db.insert_trade({
                'timestamp': '2026-01-01T00:00:00Z',
                'symbol': 'AAPL',
                'side': 'buy',
                'qty': 1,
                'status': 'filled',
                'order_id': 'test123',
                'submitted_at': '2026-01-01T00:00:00Z',
                'filled_at': '2026-01-01T00:00:10Z',
                'run_id': 'run-test',
                'risk_result': 'passed',
                'order_result': 'filled',
                'market_context': json.dumps({'price': 10.0, 'volume': 1000000}),
                'notes': 'test',
                'strategy': 'OpeningMomentum',
                'strategy_version': '1.0',
                'score': 1.0,
                'entry_price': None,
                'exit_price': None,
                'pnl': None,
                'metadata': json.dumps({}),
            })
            engine = ReplayEngine(db=db)
            report_path = os.path.join(tempdir, 'replay_comparison.json')
            output_path = engine.compare_with_scorer(out_path=report_path)
            self.assertEqual(output_path, report_path)
            with open(report_path, 'r', encoding='utf-8') as f:
                content = json.load(f)
            self.assertEqual(len(content), 1)
            self.assertEqual(content[0]['new_score'], 1)
            db.close()


if __name__ == '__main__':
    unittest.main()
