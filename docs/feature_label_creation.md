# Feature Label Construction
Main goal is to create a feature and labels and save it to the disk for future usage.

I already have the following
- [x] **SignalCreator**: A class that could create signals by return a dataframe of 1's and 0's.
- [x] **SignalEvaluator**: A class that evaluates whether the signals processed by *SignalCreator* wins the trade or not.
- [x] **EntryMaker**: A class that returns a tuple of floats represented in (entry_price, stop_loss, take_profit).

The **SignalCreator.make_signals** can take arbitrary parameters that could suit the purpose of the strategy.

## Class Diagram
Thus this could how it would look like.
```mermaid
classDiagram
    Client ..> FeatureLabelInterface : Loads parameters.
    FeatureLabelInterface o-- FeatureLabelCreator
    FeatureLabelCreator *-- SignalCreator
    FeatureLabelCreator *-- SignalEvaluator
    FeatureLabelCreator *-- EntryMaker
    
    class Client{
    }
    class EntryMaker{
    }
    class FeatureLabelCreator<<interface>>{
    }
    class FeatureLabelInterface{
    }
    class SignalEvaluator{
    }
```

## Flowchart - Feature creation from terminal
This is the general flow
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
    step8 --> step9
    step9 --> step10
    step10 --> step11
    step11 --> finish

    start(("Start"))
    step1["Client calls program from the terminal"]
    step2["Parse command arguments"]
    step3["Reads strategy_name from the arguments"]
    step4["Initialize strategy parameters"]
    step5["Creates signals_dataframe"]
    step6["Evaluate signals and return labels_dataframe"]
    step7["Copy data to feature_labels dataframe"]
    step8["Arrange feature_labels column names accordingly"]
    step9["Merge labels_dataframe to feature_labels via 'time'"]
    step10["Cleanup Nan values."]
    step11["Save data"]
    finish(("Finish"))
```

The command line argument is only a filepath pointing to the toml config that contains the following.
```toml
[[strategy]]
name = "SMACrossOver001"
desired_filename = "SMACrossOver001_data.csv"

[strategy.params]
atr_period = 3
atr_log_lag = 1
fast_sma_period = 3
slow_sma_period = 9



[[strategy]]
name = "DoubleBBands001"
filename = "%%default%%" # Much more complex so this would be in the future.

[strategy.params]
fast_bband_period = 5
slow_bband_period = 12
...
```
