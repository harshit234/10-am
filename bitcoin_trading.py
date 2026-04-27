import pandas as pd
import numpy as np

# Set random seed for reproducibility
np.random.seed(42)

def simulate_bitcoin_prices(days=60, initial_price=50000, mu=0.5, sigma=0.6):
    """
    Simulate daily Bitcoin prices using Geometric Brownian Motion (GBM).
    mu: annual drift
    sigma: annual volatility
    """
    dt = 1 / 365 # Daily time step
    prices = [initial_price]
    for _ in range(1, days):
        # GBM formula: S_t = S_{t-1} * exp((mu - 0.5 * sigma^2) * dt + sigma * sqrt(dt) * Z)
        drift = (mu - 0.5 * sigma**2) * dt
        shock = sigma * np.sqrt(dt) * np.random.normal()
        price = prices[-1] * np.exp(drift + shock)
        prices.append(price)

    dates = pd.date_range(start='2024-01-01', periods=days, freq='D')
    df = pd.DataFrame({'Date': dates, 'Price': prices})
    return df

def calculate_moving_averages(df):
    df['MA7'] = df['Price'].rolling(window=7).mean()
    df['MA30'] = df['Price'].rolling(window=30).mean()
    return df

def trading_algorithm(df, initial_balance=10000):
    balance = initial_balance
    btc_held = 0.0

    print("Daily Ledger of Trades:")
    print("-" * 50)

    position = 0
    trades_made = 0

    for i in range(len(df)):
        date = df.loc[i, 'Date'].strftime('%Y-%m-%d')
        price = df.loc[i, 'Price']
        ma7 = df.loc[i, 'MA7']
        ma30 = df.loc[i, 'MA30']

        # Wait until we have MA30
        if pd.isna(ma30):
            continue

        # Check for crossover
        if i > 0 and not pd.isna(df.loc[i-1, 'MA30']):
            prev_ma7 = df.loc[i-1, 'MA7']
            prev_ma30 = df.loc[i-1, 'MA30']

            # Crosses above (Golden Cross) -> BUY
            if prev_ma7 <= prev_ma30 and ma7 > ma30:
                if position == 0:
                    btc_bought = balance / price
                    print(f"[{date}] BUY  | Price: ${price:.2f} | MA7: {ma7:.2f} > MA30: {ma30:.2f}")
                    print(f"           Bought {btc_bought:.6f} BTC with ${balance:.2f}")
                    btc_held = btc_bought
                    balance = 0.0
                    position = 1
                    trades_made += 1

            # Crosses below (Death Cross) -> SELL
            elif prev_ma7 >= prev_ma30 and ma7 < ma30:
                if position == 1:
                    balance_gained = btc_held * price
                    print(f"[{date}] SELL | Price: ${price:.2f} | MA7: {ma7:.2f} < MA30: {ma30:.2f}")
                    print(f"           Sold {btc_held:.6f} BTC for ${balance_gained:.2f}")
                    balance = balance_gained
                    btc_held = 0.0
                    position = 0
                    trades_made += 1

    if trades_made == 0:
        print("No trades executed during this period.")

    print("-" * 50)

    # Calculate final portfolio value
    final_price = df.iloc[-1]['Price']
    final_portfolio_value = balance + (btc_held * final_price)

    print("Final Portfolio Performance:")
    print(f"Initial Balance: ${initial_balance:.2f}")
    print(f"Final Balance:   ${final_portfolio_value:.2f}")
    profit = final_portfolio_value - initial_balance
    profit_pct = (profit / initial_balance) * 100
    print(f"Total Profit:    ${profit:.2f} ({profit_pct:.2f}%)")

def main():
    df = simulate_bitcoin_prices(days=60)
    df = calculate_moving_averages(df)
    trading_algorithm(df)

if __name__ == '__main__':
    main()
