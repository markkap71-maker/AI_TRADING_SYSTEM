import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from database import DatabaseManager
from critic_adapter import CriticAdapter


class TestCriticAdapter(unittest.TestCase):
    def test_approve_high_score_passed_risk(self):
        with tempfile.TemporaryDirectory() as tempdir:
            db_path = os.path.join(tempdir, 'journal.db')
            db = DatabaseManager(path=db_path)
            critic = CriticAdapter(db=db)
            result = critic.review_candidate(
                symbol='AAPL',
                strategy='OpeningMomentum',
                strategy_version='1.0',
                score=1.5,
                risk_result='passed',
                market_context={'price': 150.0, 'volume': 1000000},
            )
            self.assertEqual(result['decision'], 'approve')
            db.close()

    def test_reject_low_score(self):
        with tempfile.TemporaryDirectory() as tempdir:
            db_path = os.path.join(tempdir, 'journal.db')
            db = DatabaseManager(path=db_path)
            critic = CriticAdapter(db=db)
            result = critic.review_candidate(
                symbol='AAPL',
                strategy='OpeningMomentum',
                strategy_version='1.0',
                score=0.5,
                risk_result='passed',
                market_context={'price': 150.0, 'volume': 1000000},
            )
            self.assertEqual(result['decision'], 'reject')
            db.close()

    def test_reject_risk_failed(self):
        with tempfile.TemporaryDirectory() as tempdir:
            db_path = os.path.join(tempdir, 'journal.db')
            db = DatabaseManager(path=db_path)
            critic = CriticAdapter(db=db)
            result = critic.review_candidate(
                symbol='AAPL',
                strategy='OpeningMomentum',
                strategy_version='1.0',
                score=1.5,
                risk_result='rejected',
                market_context={'price': 150.0, 'volume': 1000000},
            )
            self.assertEqual(result['decision'], 'reject')
            db.close()

    def test_review_missing_market_context(self):
        with tempfile.TemporaryDirectory() as tempdir:
            db_path = os.path.join(tempdir, 'journal.db')
            db = DatabaseManager(path=db_path)
            critic = CriticAdapter(db=db)
            result = critic.review_candidate(
                symbol='AAPL',
                strategy='OpeningMomentum',
                strategy_version='1.0',
                score=1.5,
                risk_result='passed',
                market_context=None,
            )
            self.assertEqual(result['decision'], 'review')
            db.close()

    def test_review_hypothesis_detects_unsupported_assumptions(self):
        with tempfile.TemporaryDirectory() as tempdir:
            db_path = os.path.join(tempdir, 'journal.db')
            db = DatabaseManager(path=db_path)
            critic = CriticAdapter(db=db)
            result = critic.review_hypothesis(
                hypothesis='higher momentum means more profit',
                assumptions=['volume_trend', 'entry_price_valid'],
                evidence={'volume_trend': 1},
            )
            self.assertEqual(result['decision'], 'review')
            self.assertIn('unsupported_assumptions', result['rationale'])
            db.close()

    def test_review_replay_result_detects_lookahead_bias(self):
        with tempfile.TemporaryDirectory() as tempdir:
            db_path = os.path.join(tempdir, 'journal.db')
            db = DatabaseManager(path=db_path)
            critic = CriticAdapter(db=db)
            result = critic.review_replay_result(
                label='lookahead_test',
                replay_data={'uses_future_data': True, 'sample_size': 50},
            )
            self.assertEqual(result['decision'], 'reject')
            self.assertIn('lookahead_bias', result['rationale'])
            db.close()

    def test_review_experiment_result_flags_incomplete_experiment(self):
        with tempfile.TemporaryDirectory() as tempdir:
            db_path = os.path.join(tempdir, 'journal.db')
            db = DatabaseManager(path=db_path)
            critic = CriticAdapter(db=db)
            experiment = {
                'experiment_id': 'exp-1234',
                'status': 'running',
                'parameter_changed': 'lookback',
                'expected_outcome': 'better timing',
            }
            result = critic.review_experiment_result(experiment)
            self.assertEqual(result['decision'], 'reject')
            self.assertIn('incomplete_experiment', result['rationale'])
            db.close()


if __name__ == '__main__':
    unittest.main()
