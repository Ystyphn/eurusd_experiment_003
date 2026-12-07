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

## Flowchart - Optimization initialization
```mermaid
flowchart LR
    initData[Initialize the candles_df]
    initPassInParams[Pass parameters in, store parameters]
    initEntryMaker[Initialize EntryMaker object]
    initIndicatorAdder[Create IndicatorApplier object]
    initSignalCreator[Create SignalCreator object]
    initSignalEvaluator[Create SignalEvaluator object]
    initCombGen[Initialize combination generator]
    startOptimization[Begin optimization with kwargs included]
    
    initData --> initEntryMaker --> initPassInParams --> initIndicatorAdder
    initIndicatorAdder --> initSignalCreator
    initSignalCreator --> initSignalEvaluator
    initSignalEvaluator --> initCombGen
    initCombGen --> startOptimization
```


## Flowchart - General parameter optimization process.
```mermaid
flowchart LR
    readStratParam[Get all relevant parameters for the current strategy.]
    generateCombination[Generate parameter combinations]

    subgraph Optimization Loop
        loopEvalTrade[For every parameter permutation]
        clearIndicators[Clear indicators for safety]
        addIndicators["`Add indicator to the dataframe, 
                        using the current parameters`"]
        evaluate[Evaluate the current parameters. Pass in kwargs]
        generateResult[Generate trade result using TradeResultFactory]
        storeResult[Store TradeResult in ResultsPool]
        hasNext{Has next param set?}
    end
    
    evaluateResults[Evaluate results using ResultEvaluator]
    
    readStratParam --> orgParamDict
    orgParamDict --> generateCombination
    generateCombination --> loopEvalTrade
    loopEvalTrade --> clearIndicators
    clearIndicators --> addIndicators
    addIndicators --> evaluate
    evaluate --> generateResult
    generateResult --> storeResult
    storeResult --> hasNext
    hasNext --> |Yes| clearIndicators
    hasNext --> |No| evaluateResults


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
    ParameterOptimizer o-- TradeResult
    ParameterOptimizer *-- TradeResultFactory
    TradeResult <|.. TradeResultFactory : Creates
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

## Flowchart - Trade evaluation
```mermaid
flowchart LR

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

**CHECKPOINT REMINDER**: YOU'RE CREATING ParameterOptimizer.evaluate_signals. Also, before proceeding to that, make sure to specify 
how you want the TOML file config to look like.

## TOML Config format
```TOML
datapath = data/file/to.csv
strategy_name = "SMACrossover"
version =     0

[strategy_parameter]
fast_sma =    "1-50"
slow_sma =    "1-150"
atr =         "1-30"
atr_log_lag = "1-24"

[entry_parameter]
atr_offset =        0.0002
reward_mul =        2.0
optim_direction = " BIDRECTIONAL" # Can be BULLISH, or BEARISH. 

[reporting_parameters]
save_results =              True # Whether or not to save in the disk.
top_n =               5 # Meaning the number of parameter sets that are required
winrate_threshold = 45 # Anything below this would be ignored.
```

## Flowchart - Main process of parameter optimization
```mermaid
flowchart LR
    start((Start))
    invokeProgram[Invoke the program from the terminal. Specify arguments]

    subgraph Main Function
        readArgs[Read arguments]
        convArgs[Convert arguments into python readable lists]
        loadData[Load the dataset to work on]
        chooseOptimizer[Choose the optimizer based on TOML file]
        passData[Pass the data to the optimizer object]
        optimize["Call optimzier object optimize() function"]
    end

    subgraph Result Reporting
        getResultPool[Get result pool from the optimizer object]
        getReportParams[Get reporting parameters from the TOML file]
        getBestStats[Get the top parameter sets]
        hasBest{"result.winrate >= winrate_threshold"?}
        showStatistics[Print statistics to the terminal. Depending on verbosity]
        doSave{Save?}
        saveBestResults[Save top parameters into one CSV]
    end

    noTopParam["`Show that there's no parameters reached 
                 or exceed winrate_threshold`"]
    finish((Finish))
    

    start --> invokeProgram
    invokeProgram --> readArgs --> convArgs --> loadData --> chooseOptimizer --> passData --> optimize

    optimize --> getResultPool --> getReportParams --> getBestStats --> hasBest

    hasBest --> |No| noTopParam --> finish
    hasBest --> |Yes| showStatistics --> doSave

    doSave --> |Yes| saveBestResults
    doSave --> |No| finish

```

## Flowchart - Gettting the top 5 best results
```mermaid
flowchart LR
    getResultPool[Get result pool]
    getTopN[Get how many top results need to be saved]

    subgraph Filling loop
        whileTopNnotFull["`While the best_results list 
                           length is lower than top_n`"]
        getMaxWinrate[Get the result object with maximum winrate]
        popMaxWinrate[Remove the result object with the current maximum winrate]
        addMaxWinrate[Add the result object to the best_results list]
        isBestResultFull{Is best_result list full?}
    end

    returnBestResults[Return the best results]

    getResultPool --> getTopN --> whileTopNnotFull
    whileTopNnotFull --> getMaxWinrate --> popMaxWinrate --> addMaxWinrate --> isBestResultFull
    isBestResultFull --> |No| getMaxWinrate
    isBestResultFull --> |Yes| returnBestResults
```
