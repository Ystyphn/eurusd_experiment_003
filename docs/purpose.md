# Experiment 003: Is 2-SMA Crossover Profitable in EURUSD?
The main purposes of this experiment are:
1. What set of parameters of the *2-SMA Crossover Strategy* were consistently profitable across different quarters of the year 2023 
to 2025 in 15-Minute Chart.

2. Can economic calendars improve the trading performance of the strategy?

3. Can I build an AI model that can boost the profit of trading.

## Strategy
## Condition
1. Only trade when there is a cross over in 2 sma (3 and 9)
2. The the candle should be above or below the 2 sma's
3. Only trade when the log return of atr(3) is below 0.20 (That's becase if it's above that point, that means there's a sudden 
increase change in volatility
4. Only trade if the atr(3) is above or equal 0.0003

## Entry
- On the close of the last candle, or immediate upon seeing that pattern

## Stop Loss
- 1.2 * ATR(3)

## Take Profit
- stop_loss * 2.0

## Features
- Log return lag 1
- SMA (3) 
- SMA (9)
- ATR (3)
- ATR Log return lag 1
- Price close
- Candle size
- Candle type (Bearish or Bullish)

## Labels
**Statement**: If I enter right now with my strategy, will I win or lose?
### Pipeline
1. 'Strategy entries' dataset
2. For every entries, evaluate the trade for 12 candles.
3. If the price reached the take profit, return 1
4. If the price reached the stop loss, return 0
5. If the price didn't reach anything but is above if long(or below if short) the entry price (return 1)
6. If the price didn't reach anything but is below if long(or above if short) the entry price (return 0)
7. Return the data sheet with the results

> [!IMPORTANT]
> Make sure to fix the alignment of everything before proceeding to train things or evaluate anything.
