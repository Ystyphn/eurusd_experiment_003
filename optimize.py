import argparse
import pathlib
import tomllib

from numpy import full
import pandas as pd

from multiprocessing import Pool
from typing import List

from fx_extern import parameter_optimizers as po
from fx_extern import reporting
from fx_extern import utils


def choose_best_params(results_pool: List[reporting.TradeResult],
                       top_n = 5,
                       winrate_threshold = 40.0) -> List[reporting.TradeResult]:
    best_result_factory = reporting.BestResultFactory(
            results_pool,
            top_n=top_n,
            winrate_threshold=winrate_threshold)
    return best_result_factory.get_best()


def is_file_exists(filename: str):
    fullpath = pathlib.Path('data/') / filename
    return fullpath.exists()


if __name__ == '__main__':
    # Initialize arguments
    parser = argparse.ArgumentParser(
            prog="Forex strategy optimizer",
            description="Shows best set of parameters that works best on a strategy")
    parser.add_argument("config") # Path to config file.toml
    args = parser.parse_args()
    
    # Read the toml file
    with open(args.config, "rb") as f:
        config = tomllib.load(f)

    # Parsing parameteters
    strat_param_parser = utils.ParameterParser()
    strat_params =  config['strategy_parameter']
    entry_params =  config['entry_parameter']
    report_params = config['reporting_parameters']
    parsed_strat_params = {}
    for param in list(strat_params.keys()):
        parsed_strat_params[param] = strat_param_parser.parse_string(strat_params[param])

    # Check if filename exists
    if is_file_exists(report_params['filename']):
        raise FileExistsError(report_params['filename'], "Already exists!")

    # Load candles
    candles_df = pd.read_csv(config["datapath"])  

    # Choose the optimizer
    match config['strategy_name']:
        case "SMACrossover":
            match config['version']:
                case _: # Version 0
                    # Begin optimization
                    optimizer = po.Ex003Optimizer(candles_df,
                                                  **parsed_strat_params,
                                                  **entry_params)
                    optim_runner = po.OptimizerRunner(
                            optimizer,
                            report_params['save_results'],
                            **report_params)
                    optim_runner.run()

        case _:
            raise Exception("No strategy named: ", config['strategy_name'])

