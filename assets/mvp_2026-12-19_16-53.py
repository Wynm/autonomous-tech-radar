#!/usr/bin/env python3
"""
Crypto Market Analytics & SMA Backtesting Engine (Micro-SaaS Core)
Uses Standard Python Libraries Only.
"""

import sys
import json
import urllib.request
import urllib.error
from datetime import datetime

class CryptoBacktester:
    def __init__(self, initial_capital=1000.0):
        self.initial_capital = initial_capital

    def fetch_live_data(self, symbol="BTCUSDT", interval="1h", limit=100):
        """Fetches public candle data from Binance API (no API key required)."""
        url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        
        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))
                # Extract close prices and timestamps
                prices = [{"time": datetime.fromtimestamp(x[0]/1000).strftime('%Y-%m-%d %H:%M'), "close": float(x[4])} for x in data]
                return prices
        except (urllib.error.URLError, Exception) as e:
            raise RuntimeError(f"Data fetch failed: {e}")

    def run_sma_strategy(self, data, fast_window=5, slow_window=20):
        """Executes SMA Crossover Backtest."""
        closes = [item['close'] for item in data]
        if len(closes) < slow_window:
            raise ValueError("Insufficient data for requested SMA windows.")

        capital = self.initial_capital
        position = 0.0  # Amount of crypto held
        trades = []
        
        # Calculate SMAs
        fast_sma = [sum(closes[i - fast_window + 1:i + 1]) / fast_window for i in range(fast_window - 1, len(closes))]
        slow_sma = [sum(closes[i - slow_window + 1:i + 1]) / slow_window for i in range(slow_window - 1, len(closes))]
        
        # Align indices
        offset = slow_window - 1
        fast_sma = fast_sma[slow_window - fast_window:]

        in_position = False

        for i in range(1, len(slow_sma)):
            curr_idx = i + offset
            price = closes[curr_idx]
            timestamp = data[curr_idx]['time']

            # Golden Cross (Buy Signal)
            if fast_sma[i] > slow_sma[i] and fast_sma[i-1] <= slow_sma[i-1] and not in_position:
                position = capital / price
                capital = 0.0
                in_position = True
                trades.append({"type": "BUY", "price": price, "time": timestamp, "capital": position * price})

            # Death Cross (Sell Signal)
            elif fast_sma[i] < slow_sma[i] and fast_sma[i-1] >= slow_sma[i-1] and in_position:
                capital = position * price
                position = 0.0
                in_position = False
                trades.append({"type": "SELL", "price": price, "time": timestamp, "capital": capital})

        # Final evaluation
        final_balance = capital if not in_position else position * closes[-1]
        profit_loss = final_balance - self.initial_capital
        return_pct = (profit_loss / self.initial_capital) * 100

        return {
            "initial_capital": self.initial_capital,
            "final_balance": round(final_balance, 2),
            "profit_loss": round(profit_loss, 2),
            "return_pct": round(return_pct, 2),
            "total_trades": len(trades),
            "trade_history": trades
        }

    def export_mcp_ai_context(self, symbol, backtest_results):
        """Formats analysis output for AI Model Context Protocol (MCP) ingestion."""
        return {
            "protocol": "MCP_CRYPTO_ANALYTICS_V1",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "asset": symbol,
            "summary": {
                "performance": f"{backtest_results['return_pct']}%",
                "net_profit": backtest_results['profit_loss'],
                "status": "PROFITABLE" if backtest_results['profit_loss'] > 0 else "UNPROFITABLE"
            },
            "raw_metrics": backtest_results
        }


def run_self_test():
    """Isolated self-test mode using deterministic mock data without external network calls."""
    print("[SELF-TEST] Initializing engine diagnostics...")
    
    # 1. Synthetic Data Generation (Simulating a clear bullish/bearish pattern)
    mock_data = []
    base_price = 100.0
    for i in range(50):
        # Generate predictable trend
        if i < 20:
            base_price -= 0.5  # Downward
        elif i < 35:
            base_price += 2.0  # Strong Upward (Trigger Golden Cross)
        else:
            base_price -= 1.5  # Downward (Trigger Death Cross)
        
        mock_data.append({
            "time": f"2023-10-01 {i:02d}:00",
            "close": round(base_price, 2)
        })

    tester = CryptoBacktester(initial_capital=1000.0)
    
    # 2. Test Strategy Execution
    results = tester.run_sma_strategy(mock_data, fast_window=3, slow_window=7)
    
    # 3. Assertions
    assert isinstance(results, dict), "Output must be a dictionary."
    assert "return_pct" in results, "Results missing 'return_pct'."
    assert results["total_trades"] > 0, "Strategy should have executed trades on mock data."
    
    # 4. MCP Export Test
    mcp_output = tester.export_mcp_ai_context("MOCK-BTC", results)
    assert mcp_output["protocol"] == "MCP_CRYPTO_ANALYTICS_V1", "MCP export format invalid."

    print("[SELF-TEST STATUS]: SUCCESS")
    print(f"[TEST METRICS]: Executed Trades: {results['total_trades']} | Final Balance: ${results['final_balance']} | Return: {results['return_pct']}%")
    sys.exit(0)


def main():
    if "--self-test" in sys.argv:
        run_self_test()

    symbol = "BTCUSDT"
    print(f"=== Crypto Backtester & AI Context Generator ===")
    print(f"Fetching live market data for {symbol}...")

    tester = CryptoBacktester(initial_capital=1000.0)
    try:
        data = tester.fetch_live_data(symbol=symbol, interval="1h", limit=100)
        results = tester.run_sma_strategy(data, fast_window=5, slow_window=20)
        mcp_context = tester.export_mcp_ai_context(symbol, results)

        print("\n--- BACKTEST RESULTS ---")
        print(f"Asset: {symbol}")
        print(f"Initial Balance: ${results['initial_capital']}")
        print(f"Final Balance:   ${results['final_balance']}")
        print(f"Profit/Loss:     ${results['profit_loss']} ({results['return_pct']}%)")
        print(f"Total Trades:    {results['total_trades']}")
        
        print("\n--- AI MCP CONTEXT OUTPUT ---")
        print(json.dumps(mcp_context, indent=2))

    except Exception as e:
        print(f"[ERROR]: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
