import pytest

import numpy as np
import pandas as pd

from ..extern.indicators import create_signals
from ..extern.trade_simulator import (make_entry, 
                                      evaluate_trade, 
                                      strategy_tester)


class TestMakeEntry:
    def test_can_make_entry(self):

        candles_df = pd.DataFrame({
            "open": [1.13600, 1.13600],
            "atr": [0.00030, 0.00030]
        })

        signals_df = pd.DataFrame({
            "long_signal": [1, 0],
            "short_signal": [0, 1]
        })

        reward = 2.0

        # Test bullish entry
        bullish_result = make_entry(
            candles_df.iloc[0],
            signals_df.iloc[0],
            reward
        )

        entry, sl, tp = bullish_result

        assert entry == 1.13600
        assert sl < entry
        assert tp > entry

        # Test bearish entry
        bearish_result = make_entry(
            candles_df.iloc[1],
            signals_df.iloc[1],
            reward
        )

        entry, sl, tp = bearish_result

        assert entry == 1.13600
        assert sl > entry
        assert tp < entry


class TestEvaluateTrade:

    @pytest.fixture
    def candles_df(self):

        data = [
            (1.13644, 1.13688, 1.13600, 1.13606),
            (1.13606, 1.13676, 1.13579, 1.13626),
            (1.13628, 1.13828, 1.13619, 1.13730),
            (1.13731, 1.13762, 1.13646, 1.13706),
            (1.13706, 1.13782, 1.13692, 1.13771),
            (1.13772, 1.13806, 1.13732, 1.13737),
            (1.13739, 1.13849, 1.13725, 1.13750),
            (1.13750, 1.13869, 1.13730, 1.13862),
            (1.13862, 1.13871, 1.13791, 1.13794),
            (1.13793, 1.13839, 1.13772, 1.13833),
            (1.13834, 1.13847, 1.13788, 1.13804),
            (1.13805, 1.13856, 1.13798, 1.13844),
            (1.13841, 1.13846, 1.13766, 1.13768),
            (1.13767, 1.13774, 1.13723, 1.13731),
            (1.13732, 1.13761, 1.13723, 1.13735),
            (1.13735, 1.13740, 1.13708, 1.13729),
            (1.13729, 1.13739, 1.13705, 1.13721),
            (1.13722, 1.13767, 1.13714, 1.13732),
            (1.13733, 1.13781, 1.13689, 1.13777),
            (1.13777, 1.13796, 1.13758, 1.13780),
            (1.13781, 1.13781, 1.13730, 1.13736),
            (1.13736, 1.13767, 1.13715, 1.13720),
            (1.13721, 1.13735, 1.13699, 1.13721),
            (1.13721, 1.13765, 1.13719, 1.13765),
            (1.13765, 1.13788, 1.13713, 1.13720),
            (1.13719, 1.13735, 1.13675, 1.13715),
            (1.13714, 1.13735, 1.13705, 1.13710),
            (1.13710, 1.13724, 1.13707, 1.13719),
            (1.13718, 1.13723, 1.13705, 1.13712),
            (1.13711, 1.13713, 1.13673, 1.13681),
            (1.13678, 1.13697, 1.13614, 1.13697),
            (1.13697, 1.13725, 1.13657, 1.13657),
            (1.13656, 1.13707, 1.13655, 1.13699),
            (1.13705, 1.13722, 1.13699, 1.13710),
            (1.13718, 1.13718, 1.13694, 1.13694),
            (1.13693, 1.13706, 1.13676, 1.13679),
            (1.13680, 1.13695, 1.13675, 1.13675),
            (1.13676, 1.13688, 1.13658, 1.13683),
            (1.13681, 1.13690, 1.13633, 1.13653),
            (1.13653, 1.13654, 1.13625, 1.13637),
            (1.13637, 1.13641, 1.13600, 1.13620),
            (1.13620, 1.13624, 1.13593, 1.13604),
            (1.13604, 1.13628, 1.13599, 1.13627),
            (1.13627, 1.13639, 1.13612, 1.13638),
            (1.13637, 1.13652, 1.13623, 1.13639),
            (1.13640, 1.13660, 1.13620, 1.13638),
            (1.13636, 1.13680, 1.13636, 1.13663),
            (1.13663, 1.13672, 1.13633, 1.13645),
            (1.13649, 1.13653, 1.13568, 1.13580),
        ]

        candles = pd.DataFrame(
            data,
            columns=["open", "high", "low", "close"]
        )

        # Generate unique 15-minute timestamps.
        candles.insert(
            0,
            "time",
            np.arange(
                1_780_000_000,
                1_780_000_000 + len(candles) * 900,
                900
            )
        )

        # Indicator columns used by create_signals().
        candles["sma_1"] = candles["close"]
        candles["sma_2"] = candles["close"]

        candles["atr"] = 0.0003
        candles["atr_log_return"] = 0.1

        return candles

    @pytest.fixture
    def signals_df(self, candles_df):

        # Intentionally generate:
        # Index 1: Long
        # Index 4: Short
        # Index 6: Long

        candles_df.loc[1, "sma_1"] = (
            candles_df.loc[1, "close"] - 0.0001
        )
        candles_df.loc[1, "sma_2"] = (
            candles_df.loc[1, "close"] - 0.0002
        )

        candles_df.loc[4, "sma_1"] = (
            candles_df.loc[4, "close"] + 0.0001
        )
        candles_df.loc[4, "sma_2"] = (
            candles_df.loc[4, "close"] + 0.0002
        )

        candles_df.loc[6, "sma_1"] = (
            candles_df.loc[6, "close"] - 0.0001
        )
        candles_df.loc[6, "sma_2"] = (
            candles_df.loc[6, "close"] - 0.0002
        )

        return create_signals(candles_df)


    def test_have_proper_columns(
        self,
        candles_df,
        signals_df
    ):

        outcomes = evaluate_trade(
            candles_df,
            signals_df,
            max_holding_period=3
        )

        assert list(outcomes.columns) == [
            "time",
            "long_outcome",
            "short_outcome"
        ]


    def test_can_properly_evaluate(
        self,
        candles_df,
        signals_df
    ):

        outcomes = evaluate_trade(
            candles_df,
            signals_df,
            max_holding_period=3
        )

        # Extract only the outcomes of actual signals.
        trade_results = [
            outcomes.loc[1, "long_outcome"],
            outcomes.loc[4, "short_outcome"],
            outcomes.loc[6, "long_outcome"]
        ]

        # Every result must be binary.
        assert set(trade_results).issubset({0, 1})

        # Must contain both wins and losses.
        assert 0 in trade_results
        assert 1 in trade_results


class TestStrategyTester:
    @pytest.fixture
    def candles_df(self):

        data = [
            (1.13644, 1.13688, 1.13600, 1.13606),
            (1.13606, 1.13676, 1.13579, 1.13626),
            (1.13628, 1.13828, 1.13619, 1.13730),
            (1.13731, 1.13762, 1.13646, 1.13706),
            (1.13706, 1.13782, 1.13692, 1.13771),
            (1.13772, 1.13806, 1.13732, 1.13737),
            (1.13739, 1.13849, 1.13725, 1.13750),
            (1.13750, 1.13869, 1.13730, 1.13862),
            (1.13862, 1.13871, 1.13791, 1.13794),
            (1.13793, 1.13839, 1.13772, 1.13833),
            (1.13834, 1.13847, 1.13788, 1.13804),
            (1.13805, 1.13856, 1.13798, 1.13844),
            (1.13841, 1.13846, 1.13766, 1.13768),
            (1.13767, 1.13774, 1.13723, 1.13731),
            (1.13732, 1.13761, 1.13723, 1.13735),
            (1.13735, 1.13740, 1.13708, 1.13729),
            (1.13729, 1.13739, 1.13705, 1.13721),
            (1.13722, 1.13767, 1.13714, 1.13732),
            (1.13733, 1.13781, 1.13689, 1.13777),
            (1.13777, 1.13796, 1.13758, 1.13780),
            (1.13781, 1.13781, 1.13730, 1.13736),
            (1.13736, 1.13767, 1.13715, 1.13720),
            (1.13721, 1.13735, 1.13699, 1.13721),
            (1.13721, 1.13765, 1.13719, 1.13765),
            (1.13765, 1.13788, 1.13713, 1.13720),
            (1.13719, 1.13735, 1.13675, 1.13715),
            (1.13714, 1.13735, 1.13705, 1.13710),
            (1.13710, 1.13724, 1.13707, 1.13719),
            (1.13718, 1.13723, 1.13705, 1.13712),
            (1.13711, 1.13713, 1.13673, 1.13681),
            (1.13678, 1.13697, 1.13614, 1.13697),
            (1.13697, 1.13725, 1.13657, 1.13657),
            (1.13656, 1.13707, 1.13655, 1.13699),
            (1.13705, 1.13722, 1.13699, 1.13710),
            (1.13718, 1.13718, 1.13694, 1.13694),
            (1.13693, 1.13706, 1.13676, 1.13679),
            (1.13680, 1.13695, 1.13675, 1.13675),
            (1.13676, 1.13688, 1.13658, 1.13683),
            (1.13681, 1.13690, 1.13633, 1.13653),
            (1.13653, 1.13654, 1.13625, 1.13637),
            (1.13637, 1.13641, 1.13600, 1.13620),
            (1.13620, 1.13624, 1.13593, 1.13604),
            (1.13604, 1.13628, 1.13599, 1.13627),
            (1.13627, 1.13639, 1.13612, 1.13638),
            (1.13637, 1.13652, 1.13623, 1.13639),
            (1.13640, 1.13660, 1.13620, 1.13638),
            (1.13636, 1.13680, 1.13636, 1.13663),
            (1.13663, 1.13672, 1.13633, 1.13645),
            (1.13649, 1.13653, 1.13568, 1.13580),
        ]

        candles = pd.DataFrame(
            data,
            columns=["open", "high", "low", "close"]
        )

        # Generate unique 15-minute timestamps.
        candles.insert(
            0,
            "time",
            np.arange(
                1_780_000_000,
                1_780_000_000 + len(candles) * 900,
                900
            )
        )

        # Indicator columns used by create_signals().
        candles["sma_1"] = candles["close"]
        candles["sma_2"] = candles["close"]

        candles["atr"] = 0.0003
        candles["atr_log_return"] = 0.1

        return candles


    @pytest.fixture
    def signals_df(self, candles_df):

        # Intentionally generate:
        # Index 1: Long
        # Index 4: Short
        # Index 6: Long

        candles_df.loc[1, "sma_1"] = (
            candles_df.loc[1, "close"] - 0.0001
        )
        candles_df.loc[1, "sma_2"] = (
            candles_df.loc[1, "close"] - 0.0002
        )

        candles_df.loc[4, "sma_1"] = (
            candles_df.loc[4, "close"] + 0.0001
        )
        candles_df.loc[4, "sma_2"] = (
            candles_df.loc[4, "close"] + 0.0002
        )

        candles_df.loc[6, "sma_1"] = (
            candles_df.loc[6, "close"] - 0.0001
        )
        candles_df.loc[6, "sma_2"] = (
            candles_df.loc[6, "close"] - 0.0002
        )

        return create_signals(candles_df)


    def test_returns_proper_columns(self, candles_df, signals_df):

        results = strategy_tester(
            candles_df,
            signals_df,
            max_holding_period=3
        )

        expected_columns = [
            "total_long_trades",
            "total_short_trades",
            "total_long_loss",
            "total_short_loss",
            "total_long_win",
            "total_short_win",
            "overall_winrate"
        ]

        assert list(results.columns) == expected_columns

    def test_no_biased_columns(self, candles_df, signals_df):

        results = strategy_tester(
            candles_df,
            signals_df,
            max_holding_period=3
        )

        result = results.iloc[0]

        total_wins = (
            result["total_long_win"] +
            result["total_short_win"]
        )

        total_losses = (
            result["total_long_loss"] +
            result["total_short_loss"]
        )

        # Ensure both wins and losses exist.
        assert total_wins > 0
        assert total_losses > 0

        # Ensure the winrate isn't completely biased.
        assert 0 < result["overall_winrate"] < 100

        # Ensure trade counts are consistent.
        assert result["total_long_trades"] == (
            result["total_long_win"] +
            result["total_long_loss"]
        )

        assert result["total_short_trades"] == (
            result["total_short_win"] +
            result["total_short_loss"]
        )
