
import pandas as pd
from pathlib import Path

# Lokasi dataset
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "asean_development.csv"

df = pd.read_csv(DATA_FILE)

# Daftar negara dan indikator yang diharapkan
countries = [
    "BRN", "KHM", "IDN", "LAO", "MYS",
    "MMR", "PHL", "SGP", "THA", "TLS", "VNM"
]

indicators = [
    "NY.GDP.PCAP.CD",
    "NY.GDP.MKTP.KD.ZG",
    "FP.CPI.TOTL.ZG",
    "SP.POP.TOTL",
    "SP.DYN.LE00.IN",
    "IT.NET.USER.ZS"
]

years = list(range(2015, 2025))

# Membuat seluruh kombinasi yang seharusnya tersedia
expected = pd.MultiIndex.from_product(
    [countries, years, indicators],
    names=["Country_Code", "Year", "Indicator_Code"]
).to_frame(index=False)

# Kombinasi yang benar-benar tersedia
actual = df[
    ["Country_Code", "Year", "Indicator_Code"]
].drop_duplicates()

# Mencari kombinasi yang belum tersedia
missing = expected.merge(
    actual,
    on=["Country_Code", "Year", "Indicator_Code"],
    how="left",
    indicator=True
)

missing = missing[missing["_merge"] == "left_only"]
missing = missing.drop(columns="_merge")

# Memeriksa duplikasi
duplicates = df.duplicated(
    subset=["Country_Code", "Year", "Indicator_Code"]
).sum()

# Memeriksa nilai kosong
null_values = df["Value"].isna().sum()

print("=" * 55)
print("AUDIT KUALITAS DATASET ASEAN")
print("=" * 55)

print("Total baris dataset:", len(df))
print("Target observasi:", len(expected))
print("Observasi tersedia:", len(actual))
print("Kombinasi belum tersedia:", len(missing))
print("Duplikasi:", duplicates)
print("Nilai kosong:", null_values)

print("\nDATA YANG BELUM TERSEDIA:")
print(missing.to_string(index=False))

# Simpan laporan data yang belum tersedia
missing.to_csv(
    BASE_DIR / "data" / "missing_observations.csv",
    index=False
)

print("\nLaporan audit tersimpan.")
print("data/missing_observations.csv")

print("\nJUMLAH DATA PER NEGARA:")
print(df.groupby("Country")["Indicator_Code"].count())
