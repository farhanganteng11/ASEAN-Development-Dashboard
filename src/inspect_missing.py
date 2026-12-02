
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "asean_development.csv"

df = pd.read_csv(DATA_FILE)

print("=" * 55)
print("PEMERIKSAAN NILAI KOSONG DATASET")
print("=" * 55)

# Menampilkan seluruh nilai kosong
missing = df[df["Value"].isna()].copy()

print("\nJumlah nilai kosong:", len(missing))

print("\nRincian nilai kosong:")
print(
    missing[
        ["Country", "Year", "Indicator", "Indicator_Code"]
    ].to_string(index=False)
)

# Ringkasan per indikator
print("\nNilai kosong per indikator:")
print(
    df.groupby("Indicator")["Value"]
    .apply(lambda x: x.isna().sum())
)

# Persentase kelengkapan
print("\nPersentase kelengkapan per indikator:")

completeness = (
    df.groupby("Indicator")["Value"]
    .apply(lambda x: x.notna().mean() * 100)
)

print(completeness.round(2).astype(str) + "%")

# Simpan laporan
missing.to_csv(
    BASE_DIR / "data" / "missing_values_detail.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nLaporan disimpan:")
print("data/missing_values_detail.csv")
