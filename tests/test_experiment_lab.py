import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from experiment_lab import ExperimentLab


class TestExperimentLab(unittest.TestCase):
    def test_propose_experiment_and_update_results(self):
        with tempfile.TemporaryDirectory() as tempdir:
            path = os.path.join(tempdir, 'experiments.json')
            lab = ExperimentLab(path=path)
            experiment_id = lab.propose_experiment(
                title='Test momentum parameter',
                reason='Validate higher lookback improves entry timing',
                expected_benefit='Better entry accuracy',
                strategy='OpeningMomentum',
                strategy_version='1.0',
                parameter_changed='lookback_window',
            )
            self.assertIsNotNone(experiment_id)

            result = lab.record_replay_result(experiment_id, {'profit': 100, 'sample_size': 30})
            self.assertTrue(result)
            result = lab.record_critic_result(experiment_id, {'decision': 'approve', 'rationale': 'sample size OK'})
            self.assertTrue(result)
            result = lab.record_hermes_result(experiment_id, {'status': 'recommended'})
            self.assertTrue(result)
            result = lab.set_status(experiment_id, 'completed')
            self.assertTrue(result)

            experiment = lab.get_experiment(experiment_id)
            self.assertEqual(experiment['status'], 'completed')
            self.assertEqual(experiment['replay_result']['profit'], 100)
            self.assertEqual(experiment['critic_result']['decision'], 'approve')
            self.assertEqual(experiment['hermes_result']['status'], 'recommended')

    def test_list_experiments_by_status(self):
        with tempfile.TemporaryDirectory() as tempdir:
            path = os.path.join(tempdir, 'experiments.json')
            lab = ExperimentLab(path=path)
            id1 = lab.propose_experiment(
                title='A',
                reason='a',
                expected_benefit='b',
                strategy='OpeningMomentum',
                strategy_version='1.0',
                parameter_changed='alpha',
            )
            id2 = lab.propose_experiment(
                title='B',
                reason='b',
                expected_benefit='c',
                strategy='OpeningMomentum',
                strategy_version='1.0',
                parameter_changed='beta',
            )
            lab.set_status(id2, 'completed')
            self.assertEqual(len(lab.list_experiments(status='proposed')), 1)
            self.assertEqual(len(lab.list_experiments(status='completed')), 1)


if __name__ == '__main__':
    unittest.main()
