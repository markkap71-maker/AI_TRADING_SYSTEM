import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from database import DatabaseManager
from journal import TradeJournal


class TestTradeJournal(unittest.TestCase):
    def test_log_trade_writes_csv_and_db(self):
        with tempfile.TemporaryDirectory() as tempdir:
            csv_path = os.path.join(tempdir, 'journal.csv')
            db_path = os.path.join(tempdir, 'journal.db')
            db = DatabaseManager(path=db_path)
            journal = TradeJournal(path=csv_path, db=db)
            journal.log_trade(
                symbol='AAPL',
                side='buy',
                qty=1,
                status='filled',
                order_id='test123',
                submitted_at='2026-01-01T00:00:00Z',
                filled_at='2026-01-01T00:00:10Z',
                notes='test',
                strategy='OpeningMomentum',
                strategy_version='1.0',
                score=1.0,
                risk_result='passed',
                order_result='filled',
                market_context={'price': 10.0, 'volume': 1000000},
            )

            with open(csv_path, 'r', encoding='utf-8') as file:
                content = file.read()
            self.assertIn('test123', content)
            rows = db.query('trades', filters={'order_id': 'test123'})
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]['strategy_version'], '1.0')
            journal.close()
            db.close()


if __name__ == '__main__':
    unittest.main()
