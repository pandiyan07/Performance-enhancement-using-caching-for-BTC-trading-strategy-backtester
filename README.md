# Project Title

**High-Speed Bollinger Band Strategy Backtester**

A high-performance Python backtesting engine that optimizes Bollinger Band trading strategies on Bitcoin futures using cached indicator calculations and efficient trade simulation by equally splitting the workload on all available CPU cores using python multiprocessing.

Built on - October 2024

## Table of Contents

-   [About The Project](#about-the-project)
-   [Built With](#built-with)
-   [Key Features](#key-features)
-   [Getting Started](#getting-started)
-   [Technologies Used
    (Prerequisites)](#technologies-used-prerequisites)
-   [Installation](#installation)
-   [Usage](#usage)
-   [Project Structure](#project-structure)
-   [How It Works](#how-it-works)
-   [Main Python Functions](#main-python-functions)
-   [Disclaimer](#disclaimer)
-   [License Description](#license-description)

## About The Project

This project is a performance-optimized trading strategy backtester
built for evaluating Bollinger Band breakout strategies. It calculates
Bollinger Bands, simulates long and short trades with dynamic trailing
stop-loss management, caches repeated computations using `lru_cache`,
and produces detailed trading statistics. The program is structured to
minimize repeated indicator calculations while supporting
multiprocessing for faster execution.

### Built With

-   Python 3
-   pandas
-   pandas-ta
-   NumPy
-   tvDatafeed
-   multiprocessing
-   functools (lru_cache)
-   datetime
-   re

### Key Features

-   Bollinger Band calculation
-   Long and short trade simulation
-   Dynamic trailing stop-loss
-   Cached report generation
-   Multiprocessing support
-   Profit/Loss analytics
-   Win-rate calculation
-   Trade report generation
-   Optimized backtesting workflow

## Getting Started

### Technologies Used (Prerequisites)

-   Python 3.10+
-   pip
-   TradingView account (optional)
-   Internet connection

Required packages: - pandas - pandas-ta - numpy - tvDatafeed

### Installation

``` bash
git clone https://github.com/pandiyan07/Performance-enhancement-using-caching-for-BTC-trading-strategy-backtester.git
cd Performance-enhancement-using-caching-for-BTC-trading-strategy-backtester
pip install pandas pandas-ta numpy tvDatafeed
python "increasing the bactest speed.py"
```

## Usage

``` bash
python "increasing the bactest speed.py"
```

The script calculates Bollinger Bands, executes simulated trades,
applies trailing stop-loss logic, and prints summarized strategy
performance.

## Project Structure

``` text
increasing the bactest speed.py
│
├── REPORT_GENERATOR()          # Executes complete trade simulation and performance analysis
├── BOLLINGER_BAND_CALCULATOR() # Calculates Bollinger Bands and bandwidth
├── TRADER()                    # Runs the backtest using calculated indicators
└── __main__                    # Demonstrates execution using sample data
```

## How It Works

1.  Load historical or sample OHLC data.
2.  Calculate Bollinger Bands.
3.  Compute Bollinger Band bandwidth.
4.  Iterate through every candle.
5.  Evaluate Long entry conditions.
6.  Evaluate Short entry conditions.
7.  Track open positions.
8.  Update trailing stop-loss.
9.  Exit positions using trend reversal or trailing stop.
10. Record trade statistics.
11. Calculate profitability metrics.
12. Return summarized backtesting results.

## Main Python Functions

  -----------------------------------------------------------------------
  Function                       Description
  ------------------------------ ----------------------------------------
  REPORT_GENERATOR()             Core backtesting engine that executes
                                 trades, manages stop-losses, calculates
                                 statistics and builds trade reports.

  BOLLINGER_BAND_CALCULATOR()    Calculates Bollinger Bands and Bollinger
                                 Bandwidth for the input dataset.

  TRADER()                       Executes the strategy using precomputed
                                 indicators and invokes the report
                                 generator.
  -----------------------------------------------------------------------

## Disclaimer

This project is intended for educational purposes, quantitative research
and strategy development only. It should not be used directly for live
trading without additional testing and risk management.

## License Description

Recommended License: MIT License.

Permission is granted to use, modify, distribute and commercialize the
software while retaining the original copyright notice and license.
