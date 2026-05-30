from alpaca.trading.client import TradingClient
from config import ALPACA_API_KEY, ALPACA_SECRET_KEY, PAPER

client = TradingClient(
    ALPACA_API_KEY,
    ALPACA_SECRET_KEY,
    paper=PAPER
)

account = client.get_account()

print("Connected:", account.status)