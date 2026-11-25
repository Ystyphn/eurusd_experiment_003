# Purpose
This tool aims to find the best sets of parameters that could provide the best win rate.

But to do that, I first need to create a function, or class that could run permutations for me in a way like this:
```python
combinations = MyPermutation(
    {
        "atr": 1, 2, 3,
        "fast_sma": "1-200",
        "slow_sma": "1-200",
        "atr_log_lag": "1-10",
    })

print(combinations) # Should return arrays of combinations in a list of tuples 
                    # [(atr_period, fast_sma, slow_sma, atr_log_lag), ...]
```
**Solution**: Now it turns out that there's already a class for this named `sklearn.model_selection.ParameterGrid`


## Flowchart - How the parameter optimization would execute.
```mermaid
flowchart TD
    start(("Start"))
    step1["Invoke the program from the terminal"]
    step2["Load config parameters"]
    step3["Parse indicator parameters from TOML file (string_parameters)"]
    step4["Initialize necessary ParameterOptimizer object"]
    step5["Load candles' data from the disk"]
    step6["Generate parameter combinations"]
    step7["Generate trade_reports object array"]
    step8["For each combination"]
    step9["Reinitialize indicator columns using combination parameters"]
    step10["Generate signals_df using the current combination parameters"]
    step11["Evaluate signals_df and create outcomes_df"]
    step12["Calculate total wins and losses. Record them in the reports object"]
    step13["Append report object to trade_reports"]
    step14@{ shape: diamond, label: "Has next combination?" }
    step15["Compile trade_reports into one CSV, including the corresponding parameters"]
    step16["Save reports in data"]
    finish(("Finish"))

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
    step11 --> step12
    step12 --> step13
    step13 --> step14
    step14 -- Yes --> step9
    step14 -- No --> step15
    step15 --> step16
    step16 --> finish
```

But first I need to reconfigure objects relationships.
- **SignalCreator**: Returns signals_df (long_signals, short_signals)
- **SignalEvaluator**: Returns outcomes_df (long_outcomes, short_outcomes)
- **EntryMaker**: Utilized to create parameters fro *SignalEvaluator*
- **IndicatorApplier**: Adds indicators to the dataset

- [ ] However, I should refit **SignalCreator** first.

```mermaid
classDiagram
    Client --> ParameterParser : Parse the parameters into python readable format from string.
    Client --> ParameterOptimizer : Candles data in. Pass parsed parameters. Begin optimizing.
    ParameterOptimizer *--> IndicatorApplier : Applies indicators
    ParameterOptimizer *--> SignalCreator : Creates signals
    ParameterOptimizer *--> SignalEvaluator : Evaluates signals. Return outcomes_df
    ParameterOptimizer *--> EntryMaker : Creates entry details (entry_price, stop_loss, take_profit)
    ParameterOptimizer *--> CombinationGenerator : Generate unique parameter combinations
    EntryMaker -- SignalEvaluator : Specifies entry details
    
    
    class Client
    class ParameterParser{
        + parse_params(params: Dict) Dict
        + parse_string(string) 

    }
    class ParameterOptimizer<<interface>>{
        # _indicator_applier: IndicatorApplier
        # _signal_creator: SignalCreator
        # _signal_evaluator: SignalEvaluator
        # _combination_generator: CombinationGenerator

        + add_indicators(kwargs)*
        + create_signals(dataframe: pd.Dataframe)*
        + evaluate_signals(candles_df, signals) pd.DataFrame
        + optimize(candels_df: pd.DataFrame, parameters) pd.DataFrame*
    }
    class CombinationGenerator{
        - __next__(self) 
        + generate_combination(params: Dict)
        + reset()
        
    }
    class IndicatorApplier
    class SignalCreator<<interface>>
    class SignalEvaluator
    class EntryMaker<<interface>>

```
Class checklist
- [ ] Client
- [ ] ParameterOptimizer <<interface>>
- [x] CombinationGenerator
- [x] ParameterParser
- [x] IndicatorApplier
- [x] SignalCreator <<interface>>
- [x] EntryMaker <<interface>>

## Flowchart for trade evaluation
```mermaid
flowchart TD

    start(("Start"))
    step1["Receive candles dataframe and signals dataframe"]
    init_df["Initialize outcomes_df"]
    step2["For every index in both signals and candles"]
    step3["Initialize current candle and signal based on index"]
    
    subgraph TradeEvaluationLoop
        %% If No, jump back to step 3, else jump to step 5
        step4@{shape: diamond, label: "Is signals at index trade?"}
        step5["Generate entries for the current candle"]
        step6["Initialize trade window"]
        step7["Identify trend type"]
        step6["Run the evaluation"]
        step8["Store result in the outcomes_df"]

        %% If No, jump to step 10, else jump back to step 4
        step9@{shape: diamond, label: "Has next index"}
    end

    step10["Return outcomes_df"]

    finish(("Finish"))

    start --> step1
    step1 --> init_df
    init_df --> step2
    step2 --> step3
    step3 --> step4

    step4 -->|Yes| step5
    step4 -->|No| step3

    step5 --> step6
    step6 --> step7
    step7 --> step8
    step8 --> step9
    step9 -->|Yes| step4 
    step9 -->|No| step10

    step10 --> step11
    step11 --> finish
```


YOU'RE CREATING ParameterOptimizer.evaluate_signals. Also, before proceeding to that, make sure to specify how you want the TOML file
config to look like.

## TOML Config format
```toml
[strategy_parameter]
strategy_name = "SMACrossover"
version = 0
fast_sma = "1-50"
slow_sma = "1-150"
atr = "1-30"
atr_log_lag = "1-24"

[entry_parameter]
atr_offset = 0.0002
reward_mul = 2.0
optim_direction = "BIDRECTIONAL" # Can be BULLISH, or BEARISH. 
```
