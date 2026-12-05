import pandas as pd

df = pd.read_csv("Dataset final.csv", dtype={"Código FIPS": str})
print(df.shape)
print(df.dtypes)
print(df.head())

print(df.isna().sum())
print(df.duplicated(subset=["Código FIPS", "Año"]).sum())
df["Código FIPS"] = df["Código FIPS"].str.zfill(5)
df["Año"] = df["Año"].astype(int)