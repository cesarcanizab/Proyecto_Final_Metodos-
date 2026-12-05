import pandas as pd

df = pd.read_csv("Dataset final.csv", dtype={"Código FIPS": str})
print(df.shape)
print(df.dtypes)
print(df.head())