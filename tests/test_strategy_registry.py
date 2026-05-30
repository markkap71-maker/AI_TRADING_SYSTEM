import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from strategy_registry import StrategyRegistry
from strategy import StrategyFactory


class TestStrategyRegistry(unittest.TestCase):
    def test_load_registry_and_default(self):
        with tempfile.TemporaryDirectory() as tempdir:
            path = os.path.join(tempdir, 'strategy_registry.json')
            with open(path, 'w', encoding='utf-8') as file:
                json.dump([
                    {
                        'name': 'OpeningMomentum',
                        'version': '1.0',
                        'description': 'Test',
                        'parameters': {'min_price': 1, 'min_volume': 1},
                        'status': 'active',
                    }
                ], file)
            registry = StrategyRegistry(path=path)
            default_strategy = registry.default_strategy()
            self.assertIsNotNone(default_strategy)
            self.assertEqual(default_strategy.name, 'OpeningMomentum')
            self.assertEqual(default_strategy.version, '1.0')

            strategy = StrategyFactory.create_from_definition(default_strategy.__dict__)
            self.assertEqual(strategy.identifier, 'OpeningMomentum_v1.0')
            scored = strategy.score_candidates([{'symbol': 'AAPL', 'price': 10, 'volume': 1000000}])
            self.assertEqual(scored[0]['score'], 1.0)


if __name__ == '__main__':
    unittest.main()
