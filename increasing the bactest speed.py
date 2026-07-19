from tvDatafeed import TvDatafeed, Interval
from functools import lru_cache
import pandas as pd
import pandas_ta as ta
import numpy as np
import time
from datetime import datetime
import re
import multiprocessing

current_process = multiprocessing.current_process()
process_name = current_process.name
event = multiprocessing.Event()

@lru_cache(maxsize=None)
def REPORT_GENERATOR(df, price_data, date_time_list, bollinger_length, bollinger_std_dev,
                    bollinger_bandwidth, total_p_and_l, event, total_trades_taken, percentage_profitable,
                    bollinger_length_list, lp_and_l, sp_and_l, tsl_percentage, bollinger_std_dev_list, bollinger_bandwidth_list, tsl_perc):
    long_trade_active = short_trade_active = False
    Ltrade = Strade = []
    Lt = St = 1

    long_data = {"entry_price": [], "exit_price": [], "close_price": [], "p_and_l": [], "date_time": [],
                "bb_bandwidth": [], "ema_hl2": [], "candle_open": [], "candle_close": [], "sl": []}

    short_data = {"entry_price": [], "exit_price": [], "close_price": [], "p_and_l": [], "date_time": [],
                "bb_bandwidth": [], "ema_hl2": [], "candle_open": [], "candle_close": [], "sl": []}

    long_trade_max_profit = short_trade_max_profit = 0

    for index, row in df.iterrows():
        if not long_trade_active and not short_trade_active:
            if (row.iloc[7] - row.iloc[5] >= bollinger_bandwidth and row['open'] > row.iloc[6] and row['close'] > row.iloc[6]):
                long_trade_active = True
                long_data["entry_price"].append(round(price_data[index], 0))
                long_data["date_time"].append(date_time_list[index])
                long_data["bb_bandwidth"].append(round(row.iloc[8] - row.iloc[5], 0))
                long_data["ema_hl2"].append(row.iloc[1])
                long_data["candle_open"].append(row['open'])
                long_data["candle_close"].append(row['close'])
            elif (row.iloc[7] - row.iloc[5] >= bollinger_bandwidth and row['open'] < row.iloc[6] and row['close'] < row.iloc[6]):
                short_trade_active = True
                short_data["entry_price"].append(round(price_data[index], 0))
                short_data["date_time"].append(date_time_list[index])
                short_data["bb_bandwidth"].append(round(row.iloc[8] - row.iloc[5], 0))
                short_data["ema_hl2"].append(row.iloc[1])
                short_data["candle_open"].append(row['open'])
                short_data["candle_close"].append(row['close'])

        if long_trade_active and row['open'] < row.iloc[6] and row['close'] < row.iloc[6]:
            long_trade_active = False
            p_and_l = price_data[index] - long_data["entry_price"][-1]
            long_data["exit_price"].append(0)
            long_data["close_price"].append(round(price_data[index], 0))
            long_data["p_and_l"].append(round(p_and_l, 0))
            Ltrade.append(Lt)
            Lt += 1

        if long_trade_active:
            if long_trade_max_profit == 0:
                long_trade_max_profit = price_data[index]
            elif price_data[index] > long_trade_max_profit:
                long_trade_max_profit = price_data[index]
            elif price_data[index] < long_trade_max_profit:
                long_profit = long_trade_max_profit - long_data["entry_price"][-1]
                ltsl = long_data["entry_price"][-1] + long_profit * tsl_perc
                if ltsl > price_data[index]:
                    long_trade_active = False
                    p_and_l = price_data[index] - long_data["entry_price"][-1]
                    long_data["exit_price"].append(round(price_data[index], 0))
                    long_data["close_price"].append(0)
                    long_data["p_and_l"].append(round(p_and_l, 0))
                    Ltrade.append(Lt)
                    long_trade_max_profit = 0
                    Lt += 1
                    long_data["sl"].append(f'{ltsl}({price_data[index]})')

        if short_trade_active and row['open'] > row.iloc[6] and row['close'] > row.iloc[6]:
            short_trade_active = False
            p_and_l = short_data["entry_price"][-1] - price_data[index]
            short_data["exit_price"].append(0)
            short_data["close_price"].append(round(price_data[index], 0))
            short_data["p_and_l"].append(round(p_and_l, 0))
            Strade.append(St)
            St += 1

        if short_trade_active:
            if short_trade_max_profit == 0:
                short_trade_max_profit = price_data[index]
            elif price_data[index] < short_trade_max_profit:
                short_trade_max_profit = price_data[index]
            elif price_data[index] > short_trade_max_profit:
                short_profit = short_data["entry_price"][-1] - short_trade_max_profit
                stsl = short_data["entry_price"][-1] - short_profit * tsl_perc
                if stsl < price_data[index]:
                    short_trade_active = False
                    p_and_l = short_data["entry_price"][-1] - price_data[index]
                    short_data["exit_price"].append(round(price_data[index], 0))
                    short_data["close_price"].append(0)
                    short_data["p_and_l"].append(round(p_and_l, 0))
                    Strade.append(St)
                    St += 1
                    short_data["sl"].append(f'{stsl}({price_data[index]})')

    if len(long_data["entry_price"]) > len(long_data["exit_price"]):
        Ltrade.append(len(long_data["entry_price"]))
        long_data["exit_price"].append(0)
        long_data["close_price"].append(0)
        long_data["p_and_l"].append(0)

    if len(short_data["entry_price"]) > len(short_data["exit_price"]):
        Strade.append(len(short_data["entry_price"]))
        short_data["exit_price"].append(0)
        short_data["close_price"].append(0)
        short_data["p_and_l"].append(0)

    long_loss = [l for l in long_data["p_and_l"] if l < 0]
    long_profit = [l for l in long_data["p_and_l"] if l >= 0]
    short_loss = [s for s in short_data["p_and_l"] if s < 0]
    short_profit = [s for s in short_data["p_and_l"] if s >= 0]

    def update_trade_data(trade, data, border_line):
        trade.update({
            'Trade no': list(range(1, len(data["entry_price"]) + 1)),
            'Entry price': data["entry_price"],
            'Entry EMA': data["ema_hl2"],
            'Entry candle O': data["candle_open"],
            'Entry candle C': data["candle_close"],
            '[': border_line,
            ']': border_line,
            'Close price': data["close_price"],
            'SL': data["sl"],
            'SL Exit price': data["exit_price"],
            'P&L': data["p_and_l"],
            'BB bandwidth': data["bb_bandwidth"]
        })

    long_trade = {}
    short_trade = {}
    update_trade_data(long_trade, long_data, ['|' for _ in range(len(Ltrade))])
    update_trade_data(short_trade, short_data, ['|' for _ in range(len(Strade))])

    long_trade_df = pd.DataFrame(long_trade).set_index('Trade no')
    short_trade_df = pd.DataFrame(short_trade).set_index('Trade no')

    def get_trade_dfs(trade_df):
        profit_df = trade_df[trade_df['P&L'] > 0].sort_values(by='P&L', ascending=False)
        loss_df = trade_df[trade_df['P&L'] <= 0].sort_values(by='P&L', ascending=True)
        return profit_df, loss_df

    plt_df, llt_df = get_trade_dfs(long_trade_df)
    pst_df, lst_df = get_trade_dfs(short_trade_df)

    a = len(plt_df) + len(pst_df) + len(llt_df) + len(lst_df)
    b = len(plt_df) + len(pst_df)

    event.set()
    tsl_percentage.append(tsl_perc)
    lp_and_l.append(sum(long_data["p_and_l"]))
    sp_and_l.append(sum(short_data["p_and_l"]))
    total_p_and_l.append(sum(long_data["p_and_l"]) + sum(short_data["p_and_l"]))
    total_trades_taken.append(len(long_trade_df) + len(short_trade_df))
    percentage_profitable.append((b / max(a, 1)) * 100)
    bollinger_length_list.append(bollinger_length)
    bollinger_std_dev_list.append(bollinger_std_dev)
    bollinger_bandwidth_list.append(bollinger_bandwidth)

    return (
        long_trade_df,
        short_trade_df,
        len(plt_df),
        len(llt_df),
        len(pst_df),
        len(lst_df),
        (len(plt_df) / max(len(long_trade_df), 1)) * 100,
        (len(llt_df) / max(len(long_trade_df), 1)) * 100,
        (len(pst_df) / max(len(short_trade_df), 1)) * 100,
        (len(lst_df) / max(len(short_trade_df), 1)) * 100,
        sum(long_data["p_and_l"]),
        sum(short_data["p_and_l"]),
        sum(long_data["p_and_l"]) + sum(short_data["p_and_l"]),
        (b / max(a, 1)) * 100
    )

def BOLLINGER_BAND_CALCULATOR(df, length, std_dev):
    # Calculate Bollinger Bands
    bollinger_bands = ta.bbands(df['hl2'], length=length, std=std_dev)
    
    # Extract the upper, middle, and lower bands
    df['BBU'] = bollinger_bands['BBU_20_2.0']
    df['BBM'] = bollinger_bands['BBM_20_2.0']
    df['BBL'] = bollinger_bands['BBL_20_2.0']
    
    # Calculate Bollinger Bandwidth
    df['bb_bw'] = (df['BBU'] - df['BBL']) / df['hl2']
    
    return df

def TRADER(df, price_data, date_time_list, bollinger_length, bollinger_std_dev, tsl_percentage, event, lock):
    report_result = REPORT_GENERATOR(
        df, price_data, date_time_list, bollinger_length, bollinger_std_dev,
        df['bb_bw'].mean(), [], event, [], [], [], [], [], [], tsl_percentage
    )

    with lock:
        print(report_result)

if __name__ == "__main__":
    # Example of how to call these functions with some dummy data
    # This section should be replaced with the actual implementation of fetching and processing your data
    df = pd.DataFrame({
        'hl2': np.random.randn(1000),
        'open': np.random.randn(1000),
        'close': np.random.randn(1000)
    })
    price_data = np.random.randn(1000)
    date_time_list = pd.date_range(start='1/1/2020', periods=1000)

    bollinger_length = 20
    bollinger_std_dev = 2
    tsl_percentage = 0.5
    event = multiprocessing.Event()
    lock = multiprocessing.Lock()

    df = BOLLINGER_BAND_CALCULATOR(df, bollinger_length, bollinger_std_dev)
    TRADER(df, price_data, date_time_list, bollinger_length, bollinger_std_dev, tsl_percentage, event, lock)