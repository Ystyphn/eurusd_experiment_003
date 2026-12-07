# Indicator Applier problem. 
I just realized that the design of my indicator applier relies heavily on the candles dataframe. When I checked it, it actually
shows that it literally embodies an instance of a candles_df because I made it that way. 

Like, when I tried creating a dataframe with indicators included, the IndicatorApplier changes the candles_df itself. The original.
This won't work with what I currently wanted because I need different parameters per indicators to actually make it work. Because
what I want is to check the winrate of a trade depending on the parameters of the indicators I supplied. And as for the parameters,
it would be automatically looped through, meaning the dataset used in certain 'i' **will** not be used on the next 'i' because I
need a different parameters by then.


# Solution I could think of.
Make it so that the IndicatorApplier retains the original dataset supplied to it. And create a copy of that dataset and work on it.
I would also provide another methods like 'clear()': delete the self.modded_candles_df and reset(): reassign the original dataset
to the self.modded_candles_df for next use.
