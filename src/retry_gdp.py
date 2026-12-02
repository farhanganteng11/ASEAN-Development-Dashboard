
import requests
import pandas as pd
import time

from pathlib import Path
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Lokasi proyek
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "asean_development.csv"

# Negara ASEAN
countries = {
    "BRN": "Brunei Darussalam",
    "KHM": "Cambodia",
    "IDN": "Indonesia",
    "LAO": "Laos",
    "MYS": "Malaysia",
    "MMR": "Myanmar",
    "PHL": "Philippines",
    "SGP": "Singapore",
    "THA": "Thailand",
    "TLS": "Timor-Leste",
    "VNM": "Vietnam"
}

# Dua indikator yang belum berhasil
indicators = {
    "NY.GDP.PCAP.CD": "GDP_per_capita",
    "NY.GDP.MKTP.KD.ZG": "GDP_growth"
}

session = requests.Session()

retry = Retry(
    total=5,
    backoff_factor=3,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"]
)

adapter = HTTPAdapter(max_retries=retry)
session.mount("https://", adapter)

session.headers.update({
    "User-Agent": "ASEAN-Development-Dashboard/1.0"
})

records = []

print("MENGAMBIL ULANG DATA GDP WORLD BANK")

for code, name in countries.items():

    for indicator_code, indicator_name in indicators.items():

        url = (
            f"https://api.worldbank.org/v2/country/"
            f"{code}/indicator/{indicator_code}"
        )

        params = {
            "date": "2015:2024",
            "format": "json",
            "per_page": 100
        }

        print(f"\n{name} - {indicator_name}")

        try:
            response = session.get(
                url,
                params=params,
                timeout=(30, 90)
            )

            response.raise_for_status()

            result = response.json()

            if not isinstance(result, list) or len(result) < 2:
                print("Respons tidak valid.")
                continue

            data = result[1] or []

            for item in data:

                records.append({
                    "Country_Code": code,
                    "Country": name,
                    "Year": int(item["date"]),
                    "Indicator_Code": indicator_code,
                    "Indicator": indicator_name,
                    "Value": item["value"]
                })

            print(f"Berhasil menerima {len(data)} baris.")

        except requests.exceptions.RequestException as error:
            print(f"Gagal: {error}")

        time.sleep(0.5)

# Periksa hasil
if not records:
    raise RuntimeError(
        "Data GDP belum berhasil diperoleh. "
        "Data lama tetap dipertahankan."
    )

# Baca dataset lama
df_old = pd.read_csv(DATA_FILE)

# Gabungkan data lama dan baru
df_new = pd.DataFrame(records)

df_combined = pd.concat(
    [df_old, df_new],
    ignore_index=True
)

# Hindari data ganda
df_combined = df_combined.drop_duplicates(
    subset=[
        "Country_Code",
        "Year",
        "Indicator_Code"
    ],
    keep="last"
)

df_combined = df_combined.sort_values(
    ["Country", "Year", "Indicator"]
)

# Simpan dataset terbaru
df_combined.to_csv(
    DATA_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\n================================")
print("HASIL PENGAMBILAN ULANG GDP")
print("================================")

print("Total baris:", len(df_combined))

print("\nJumlah data setiap indikator:")
print(df_combined.groupby("Indicator").size())

print("\nNilai kosong:")
print(
    df_combined.groupby("Indicator")["Value"]
    .apply(lambda x: x.isna().sum())
)

print("\nDataset berhasil diperbarui:")
print(DATA_FILE)
