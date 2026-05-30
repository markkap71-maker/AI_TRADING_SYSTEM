from pathlib import Path

files = {
    "main.py": 'print("AI Trading System started")\n',

    "config.py": '''
import os
from dotenv import load_dotenv

load_dotenv()

ALPACA_API_KEY = os.getenv("ALPACA_API_KEY")
ALPACA_SECRET_KEY = os.getenv("ALPACA_SECRET_KEY")
PAPER = True
''',

    "broker.py": '''
from alpaca.trading.client import TradingClient
from config import ALPACA_API_KEY, ALPACA_SECRET_KEY, PAPER

client = TradingClient(
    ALPACA_API_KEY,
    ALPACA_SECRET_KEY,
    paper=PAPER
)

account = client.get_account()

print("Connected:", account.status)
''',

    "run_scanner.py": '''
print("Scanner module placeholder")
''',

    "run_positions.py": '''
print("Positions module placeholder")
'''
}

for filename, content in files.items():
    Path(filename).write_text(content.strip(), encoding="utf-8")
    print("Created:", filename)

print("PROJECT SETUP COMPLETE")
