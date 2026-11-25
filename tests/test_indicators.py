import pytest

import numpy as np
import pandas as pd

from ..extern.indicators import (add_indicators, 
                                 create_signals)


class TestAddIndicators:
    @pytest.fixture
    def candles_df(self):
        data = {
            "time": [1.78e9] * 10,
            "open": [
                1.13644, 1.13606, 1.13628, 1.13731, 1.13706,
                1.13772, 1.13739, 1.13750, 1.13862, 1.13793
            ],
            "high": [
                1.13688, 1.13676, 1.13828, 1.13762, 1.13782,
                1.13806, 1.13849, 1.13869, 1.13871, 1.13839
            ],
            "low": [
                1.13600, 1.13579, 1.13619, 1.13646, 1.13692,
                1.13732, 1.13725, 1.13730, 1.13791, 1.13772
            ],
            "close": [
                1.13606, 1.13626, 1.13730, 1.13706, 1.13771,
                1.13737, 1.13750, 1.13862, 1.13794, 1.13833
            ],
            "tick_volume": [
                1410, 1755, 2081, 1511, 1466,
                1256, 1635, 1159, 986, 1116
            ],
            "spread": [19] * 10,
            "real_volume": [0] * 10
        }

        return pd.DataFrame(data)


    def test_add_indicators(self, candles_df):
        original_columns = candles_df.columns.tolist()
        original_data = candles_df.copy(deep=True)

        add_indicators(
            candles_df,
            atr_period=3,
            atr_log_return_lag=1,
            sma_1_period=3,
            sma_2_period=5
        )

        expected_columns = {
            "atr",
            "atr_log_return",
            "sma_1",
            "sma_2"
        }

        # Check that all indicators were added
        assert expected_columns.issubset(candles_df.columns)

        # Check that original columns remain unchanged
        pd.testing.assert_frame_equal(
            candles_df[original_columns],
            original_data
        )

        # Check that indicator columns contain numeric values
        for column in expected_columns:
            assert pd.api.types.is_numeric_dtype(candles_df[column])

        # Check ATR warm-up period
        assert candles_df["atr"].iloc[:3].isna().all()

        # Check ATR values after warm-up
        assert candles_df["atr"].iloc[3:].notna().all()

        # Check ATR log return warm-up period
        assert candles_df["atr_log_return"].iloc[:4].isna().all()

        # Check SMA warm-up periods
        assert candles_df["sma_1"].iloc[:2].isna().all()
        assert candles_df["sma_2"].iloc[:4].isna().all()

        # Check that the function modifies the original DataFrame
        assert len(candles_df.columns) == len(original_columns) + 4

        # Check that DataFrame size is consistent
        assert len(candles_df) == len(original_data)


class TestCreateSignals:
    @pytest.fixture
    def candles_df(self):
        return pd.DataFrame({
            "time": [1780000000 + i * 900 for i in range(6)],

            "close": [
                1.1370,  # Bullish
                1.1350,  # Bearish
                1.1360,  # Invalid: SMA conditions fail
                1.1370,  # Invalid: ATR too low
                1.1370,  # Invalid: ATR log return too high
                1.1350   # Bearish
            ],

            "sma_1": [
                1.1360,
                1.1360,
                1.1370,
                1.1360,
                1.1360,
                1.1360
            ],

            "sma_2": [
                1.1350,
                1.1370,
                1.1360,
                1.1350,
                1.1350,
                1.1370
            ],

            "atr": [
                0.0005,
                0.0005,
                0.0005,
                0.0002,
                0.0005,
                0.0005
            ],

            "atr_log_return": [
                0.10,
                0.10,
                0.10,
                0.10,
                0.25,
                -0.10
            ]
        })


    def test_create_signals(self, candles_df):
        original_columns = candles_df.columns.tolist()

        signals = create_signals(candles_df)

        # Check output columns
        assert signals.columns.tolist() == [
            "time",
            "long_signal",
            "short_signal"
        ]

        # Check timestamps
        pd.testing.assert_series_equal(
            signals["time"],
            candles_df["time"]
        )

        # Expected signals
        expected_long = [1, 0, 0, 0, 0, 0]
        expected_short = [0, 1, 0, 0, 0, 1]

        assert signals["long_signal"].tolist() == expected_long
        assert signals["short_signal"].tolist() == expected_short

        # Check that signals contain only binary values
        assert bool(signals["long_signal"].isin([0, 1]).all())
        assert bool(signals["short_signal"].isin([0, 1]).all())

        # Ensure long and short signals never occur simultaneously
        assert not (
            (signals["long_signal"] == 1) &
            (signals["short_signal"] == 1)
        ).any()

        # Ensure original DataFrame remains unchanged
        assert candles_df.columns.tolist() == original_columns
