import pandas as pd
import numpy as np

class Backtester:
    def __init__(self, data: pd.DataFrame, initial_capital=10000):
        """
        data expected to have columns: ['time', 'open', 'high', 'low', 'close']
        """
        self.data = data.copy()
        self.initial_capital = initial_capital
        self.equity = []

    def run_sma_crossover(self, short_window=50, long_window=200):
        if self.data.empty:
            return {"error": "No data to backtest"}

        # Calculate Indicators
        self.data['SMA_Short'] = self.data['close'].rolling(window=short_window).mean()
        self.data['SMA_Long'] = self.data['close'].rolling(window=long_window).mean()

        # Signal Generation (1 = Buy, -1 = Sell/Close)
        # Using shift to avoid look-ahead bias
        self.data['Signal'] = 0
        self.data.loc[self.data['SMA_Short'] > self.data['SMA_Long'], 'Signal'] = 1
        self.data['Position'] = self.data['Signal'].shift(1)  # Enter on NEXT bar open

        # Calculate Returns
        # Simple percentage return approximation
        self.data['Market_Return'] = self.data['close'].pct_change()
        self.data['Strategy_Return'] = self.data['Market_Return'] * self.data['Position']

        # Cumulative Returns
        self.data['Equity_Curve'] = (1 + self.data['Strategy_Return']).cumprod() * self.initial_capital
        
        # Metrics
        final_equity = self.data['Equity_Curve'].iloc[-1]
        total_return = ((final_equity - self.initial_capital) / self.initial_capital) * 100
        
        # Trade Logging (Iterative approach to extract trade details)
        # Vectorized is great for equity curve, but iteration is easier for structured trade logs
        trades_list = []
        position = 0
        entry_price = 0
        entry_time = None
        
        # We already have signals, let's iterate to capture trade events
        # Signal 1 = Long, 0 = Flat. A change indicates a trade.
        
        for index, row in self.data.iterrows():
            signal = row['Signal']
            price = row['close']
            time = row['time']
            
            # Simple Logic: 
            # If Flat (0) and Signal becomes 1 -> Enter Long
            # If Long (1) and Signal becomes 0 -> Exit Long
            
            # Note: The 'Signal' calculated above is already the position we SHOULD hold.
            # But earlier we shifted it to 'Position'. Let's stick to the 'Position' column which represents holding.
            
            curr_pos = row['Position']
            
            if curr_pos == 1 and position == 0:
                # Open Long
                position = 1
                entry_price = price
                entry_time = time
            
            elif curr_pos == 0 and position == 1:
                # Close Long
                position = 0
                exit_price = price
                pnl = (exit_price - entry_price) / entry_price * 100
                trades_list.append({
                    "entry_time": str(entry_time),
                    "exit_time": str(time),
                    "entry_price": round(entry_price, 5),
                    "exit_price": round(exit_price, 5),
                    "pnl_pct": round(pnl, 2),
                    "type": "LONG"
                })

        results = {
            "initial_capital": self.initial_capital,
            "final_equity": round(final_equity, 2),
            "total_return_pct": round(total_return, 2),
            "trades_count": len(trades_list),
            "equity_curve": [
                {"time": str(t), "value": v} 
                for t, v in zip(self.data['time'], self.data['Equity_Curve'].fillna(self.initial_capital))
            ],
            "trades": trades_list
        }
        
        return results

# Helper to prepare dataframe from list of dicts
def prepare_data(history_list):
    df = pd.DataFrame(history_list)
    df['time'] = pd.to_datetime(df['time'])
    return df
