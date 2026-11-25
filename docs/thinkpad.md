# What programs do I want here?

I need something that would **evaluate the trade**. But first I need something to **create a signals** based on a certain strategy.

However, I wouldn't do any of that if I don't have any **downloader**. And we can't create any signals if the **appropriate 
indicators** were not present.

That's why, we need the following:

- [ ] Forex Data Downloader
- [ ] Indicator Applicator
- [ ] Signal Creator
- [ ] Trade Evaluator

However, there is a slight problem. I don't know whether indicator application and signal creation is a responsibility of the 
Signal Creation. 

I mean, indicator application can world closely with signal creation. I can frame it that Signal Creator would use a specific 
Indicator Applicator.

But what about the dataset? My ultimate goal is to have a feature and label. But right now, I want to evaluate what parameter offers
the highest win rate with my strategy.

---

# Strategy Tester

The goal of this project is to create a **command line tool** that could be called via:
```terminal
python strategy_tester dataset -c config.toml
```

Inside that config.toml it can be specified the following parameters
```toml
strategy_name="some_strategy"
description="uses this these [conditions] to make [entries]"

[param_set]
indicator_a=period # int | float or anything necessary to the specific strategy
indicator_b=period
...
```
 But keep in mind that the param sets should correspond to the function specified that would work on that strategy.

 With that I think this is how the Strategy Creator would be like:
 ```mermaid
classDiagram
    note "One strategy creator MUST only have one dataset. It cannot change dataset after it was made."
    StrategyCreator <|-- SMACrossOver_V0
    IndicatorApplier <|-- SMACrossOverIndicator_V0
    StrategyCreator *-- IndicatorApplier

    class StrategyCreator <<interface>>{
        - dataset : DataFrame
        # IndicatorApplier indicator_applier
        # apply_indicators()
        + StrategyCreator(dataset)
        + make_signals(params) DataFrame
    }
    class IndicatorApplier { 
        + IndicatorApplier(dataset)
        + add_atr(period)
        + add_atr_log_return(period, lag)
        + add_sma(period)
    }
    class SMACrossOver_V0{
        + atr_period: int
        + atr_log_return_threshold: float
        + atr_threshold: float
        + fast_sma_period: int
        + log_return_lag: int
        + slow_sma_period: int
        + make_signals(params) DataFrame
    }
 ```
What I want when using any SignalCreator is to do something like this

Now that I have labels creator as well as the evaluate trade, I think I should be able to proceed to the next step. I would rather
retain 2:1 reward-risk ratio but I would tweak the parameters of the indicators I would be using.
 ```python
 signal_creator = SMACrossOver_V0(dataset, true)
 signals = signal_creator.create_signal(params)
 data = signal_creator.get_dataset()
 ```

Now that we have ways to make a strategy, let's now move on to **label maker**.

**Label creation** needs the **signals**. Because this is how it should go.

After creating possible **signals**, I must **evaluate those signals** whether they'll win or not. In every entry signal that has 
a value of 1, something should **evaluate** it as a trade. If it wins, it will put 1 to the **label** corresponding it. Otherwise,
it will put 0.
```mermaid
flowchart TD
    start --> step1
    step1 --> step2
    step2 --> step3
    step3 --> step4
    step4 --> step5
    step5 --> step6
    step6 --> step7
    step7 --> step8
    step8 --> finish
    
    start(("Start"))
    finish(("End"))
    step1["Load data"]
    step2["Create signals DataFrame"]
    step3["`*evaluate_signals(candles, signals)*`"]
    step4["`Return the *labels*`"]
    step5["Sort feature names"]
    step6["`Merge *labels* and *features* via time`"]
    step7["Remove null values"]
    step8["Save data to the disk"]
 ```

And these are what I am planning to do to execute that
# Feature Label Creation (DITCHED)!!!
```mermaid
classDiagram
    Client ..> CreateFeatureLabel : Creates feature label
    CreateFeatureLabel *-- SignalCreator 
    CreateFeatureLabel ..> SignalCreator : Adds signals to the dataset
    CreateFeatureLabel *-- SignalEvaluator
    CreateFeatureLabel ..> SignalEvaluator : Simulates trades
    CreateFeatureLabel *-- EntryMaker
    CreateFeatureLabel ..> EntryMaker : Sets up stop_loss, take_profit entry price

    note for CreateFeatureLabel "Main purpose is to return an object<br>that contains sorted features and labels"
    note for SignalEvaluator "Evaluates signals, simulates <br>trade within a certain window"

    class Client{}
    class CreateFeatureLabel<<abstract>>{
        - __entry_maker: EntryMaker
        - __signal_creator: SignalCreator
        - __signal_evaluator: SignalEvaluator
        + data_path : pathlib.Path
        # _clean_data() None
        # _initialize_entry_maker() None*
        # _initialize_signal_evaluator() None*
        # _merge_feature_labels() None
        + CreateFeatureLabel(data_path: str) None
        + generate_feature_labels() -> pd.DataFrame*
        + generate_labels() -> pd.DataFrame*
    }
    class EntryMaker<<interface>>{
        + make_entry(**kwargs): List[float, float, float]*
    }
    class SignalEvaluator{
        + simulate_trade(entry_price: float, stop_loss: float, take_profit: float, trade_window: pd.DataFrame, exit_threshold: float)
    }
    class SignalCreator<<abstract>>{}
```

Now that everything is working, even the feature_labels creation, I would like to safe the data now. This time, I would keep it simple by creating a class named
DataToDisk.
```mermaid
classDiagram
    Ex003Client ..> DataToDisk : Saves feature-labels data

    class Ex003Client{
    }
    class DataToDisk{
        + save_data(data: pd.DataFrame, **kwargs) None
        + load_data(path: str | pathlib.Path) pd.DataFrame
    }
```
