import os
from dotenv import load_dotenv
from alpaca.trading.client import TradingClient

load_dotenv()

api_key = os.getenv("ALPACA_API_KEY")
secret_key = os.getenv("ALPACA_SECRET_KEY")

client = TradingClient(
    api_key=api_key,
    secret_key=secret_key,
    paper=True
)

account = client.get_account()

print("CONNECTED TO ALPACA")
print("Status:", account.status)
print("Buying Power:", account.buying_power)
print("Equity:", account.equity)
