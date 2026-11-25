Scratch Section

Initialization
1. Load the data (EURUSD(15M))
2. Apply ATR(7)
3. Apply LogReturn(ATR(7))
4. Apply SMA(3)
5. Apply SMA(9)

Evaluate candle for signal
- signals - Create new dataframe for signals
1. if SMA_3 > SMA_9 && candle_close > SMA_3 && log_atr(3) < 0.2 && atr(3) >= 0.0003:
2.    add "bullish" to signals at current index (1, 0)
3. elif SMA_3 < SMA_9 && candle_close < SMA_3 && log_atr(3) < 0.2 && atr(3) >= 0.0003:
4.    add "bearish" to signals at current index (0, 1)
5. else:
6.    add "invalid" to signals at current index (0, 0)
- return signals

Evaluate entry
```
- Evaluate for long entry
- entry_result - Initialize entry result list [long_result, short_result]
- for each candle in trade_window:
-   if candle.close is higher than take_profit:
-       entry_result[0] = 1
- Still winning if the window is exhausted but still above the entry
- if candle.close is higher than the entry:
-   entry_result[0] = 1
-
- Evaluate for short entry
- for each candle in trade_window:
-   if candle.close is lower than take_profit:
-       entry_result[1] = 1
- Still winning if the window is exhausted but still below the entry
- if candle.close is lower by stop_loss points:
    entry_result[1] = 1
```

Run simulation
```
- Remember to perform alignment check
- labels -> Create labels dataframe. Initialize with candles data [time] as well as columns long_labels, short_labels
- for every candle in dataframe:
-     if the time of the current candle is not equal to the time of the current signal
-         raise Exception("Mismatch time and signal, make an elaborate thingy yare yare yara.")
-     if the entry is made or not
-         long -> initialize long variable to 0
-         short -> initialize short variable to 0
          try:
              if entry is long:
                  long = evaluate_long_entry(trade_window, entry, take_profit, stop_loss)
              if entry is short:
                  short = evaluate_short_entry(trade_window, entry, take_profit, stop_loss)
          except Exception:
              quit()
-         labels['long_labels'] = long
-         labels['short_labels'] = short
-     else:
-         continue
- return labels
```

Label Creation Main Process
- Process command line arguments
1. For every candle exists
2.    signals = evaluate_signal(candle)
3.    simulate_trade(candle, signal)
