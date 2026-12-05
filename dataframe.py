import pandas as pd

df = pd.read_csv("Dataset final.csv", dtype={"Código FIPS": str})
print(df.shape)
print(df.dtypes)
print(df.head())

print(df.isna().sum())
print(df.duplicated(subset=["Código FIPS", "Año"]).sum())
df["Código FIPS"] = df["Código FIPS"].str.zfill(5)
df["Año"] = df["Año"].astype(int)

print(df.describe().round(2))
print("Estados:", df["Estado"].nunique())
print("Condados:", df["Código FIPS"].nunique())
print("Años:", df["Año"].min(), "a", df["Año"].max())
print(df["Fuente de los datos"].value_counts())
print(df.groupby("Año")["Condado"].count())