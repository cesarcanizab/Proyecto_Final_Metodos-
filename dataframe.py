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

pob = "Población al 1 de julio"
ant = "Población julio año anterior"
mort = "Mortalidad bruta (por mil hab.)"
nat = "Natalidad (por mil hab.)"
mintl = "Migración internacional (por mil hab.)"

muertes = df[mort] * df[pob] / 1000
nacimientos = df[nat] * df[pob] / 1000

por_anio = pd.DataFrame({
    "Muertes": muertes.groupby(df["Año"]).sum(),
    "Nacimientos": nacimientos.groupby(df["Año"]).sum(),
    "Poblacion": df.groupby("Año")[pob].sum(),
    "Poblacion anterior": df.groupby("Año")[ant].sum(),
})
por_anio["Mortalidad (por mil)"] = por_anio["Muertes"] / por_anio["Poblacion"] * 1000
por_anio["Natalidad (por mil)"] = por_anio["Nacimientos"] / por_anio["Poblacion"] * 1000
por_anio["Crecimiento (%)"] = (por_anio["Poblacion"] - por_anio["Poblacion anterior"]) / por_anio["Poblacion anterior"] * 100
print(por_anio[["Mortalidad (por mil)", "Natalidad (por mil)", "Poblacion", "Crecimiento (%)"]].round(2))

condados = muertes.groupby(df["Condado"] + ", " + df["Estado"]).sum().sort_values(ascending=False).head(10)
print(condados.round(0))

migrantes = df[mintl] * df[pob] / 1000
por_estado = pd.DataFrame({
    "Muertes": muertes.groupby(df["Estado"]).sum(),
    "Migrantes": migrantes.groupby(df["Estado"]).sum(),
    "Poblacion": df.groupby("Estado")[pob].sum(),
})
por_estado["Mortalidad (por mil)"] = por_estado["Muertes"] / por_estado["Poblacion"] * 1000
por_estado["Migracion intl (por mil)"] = por_estado["Migrantes"] / por_estado["Poblacion"] * 1000
print(por_estado[["Mortalidad (por mil)", "Migracion intl (por mil)"]].round(2))

df.to_csv("dataframe_limpio.csv", index=False)

