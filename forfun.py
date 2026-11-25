from os import dup

import pandas as pd

df = pd.DataFrame({
    "time": [
        "09:00", "09:15", "09:30", "09:45", "10:00"
    ],
    "open": [
        1.1000, 1.1010, 1.1020, 1.1015, 1.1030
    ],
    "close": [
        1.1010, 1.1020, 1.1015, 1.1030, 1.1040
    ],
    "volume": [
        100, 150, 120, 180, 200
    ]
})

deep_copy = True

print("Is deep copy true? ", deep_copy)

duplicate_df = df.copy(deep=deep_copy)
duplicate_df.loc[3, "time"] = "01:12"
duplicate_df['something_else'] = [
    100, 150, 120, 180, 200
]

def show_memory_usage():
    print("Memory Usage")
    print(df.memory_usage(deep=True))
    print(duplicate_df.memory_usage(deep=False))

def show_dataframes():
    print("Original DF")
    print(df)

    print("Duplicate DF")
    print(duplicate_df)

show_memory_usage()
#show_dataframes()

df.loc[2, "time"] = "01:12"

print("MODIFIED ORIGINAL\n")
#show_dataframes()
show_memory_usage()
