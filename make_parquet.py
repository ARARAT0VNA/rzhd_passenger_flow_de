import pandas as pd
df = pd.read_csv('clean_intercity.csv')
df.to_parquet('clean_intercity.parquet', index=False)
print("Parquet готов!")