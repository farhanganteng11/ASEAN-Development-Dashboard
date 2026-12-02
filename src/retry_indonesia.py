
import requests
import pandas as pd
from pathlib import Path
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "asean_development.csv"

# Endpoint alternatif World Bank
url = (
    "https://api.worldbank.org/v2/"
    "countries/IDN/indicators/NY.GDP.MKTP.KD.ZG"
)

params = {
    "date": "2015:2024",
    "format": "json",
    "per_page": 100
}

session = requests.Session()

retry = Retry(
    total=4,
    backoff_factor=2,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"]
)

session.mount("https://", HTTPAdapter(max_retries=retry))

print("Mengambil GDP growth Indonesia...")

response = session.get(
    url,
    params=params,
    timeout=90
)

response.raise_for_status()

result = response.json()

if not isinstance(result, list) or len(result) < 2:
    raise RuntimeError("Format respons World Bank tidak valid.")

data = result[1] or []

new_records = []

for item in data:
    new_records.append({
        "Country_Code": "IDN",
        "Country": "Indonesia",
        "Year": int(item["date"]),
        "Indicator_Code": "NY.GDP.MKTP.KD.ZG",
        "Indicator": "GDP_growth",
        "Value": item["value"]
    })

new_df = pd.DataFrame(new_records)

# Pastikan tahun yang diterima benar
new_df = new_df[
    new_df["Year"].between(2015, 2024)
]

if len(new_df) != 10:
    raise RuntimeError(
        f"Data yang diterima hanya {len(new_df)} baris. "
        "Dataset lama tidak diubah."
    )

# Baca dataset lama
old_df = pd.read_csv(DATA_FILE)

# Gabungkan dan hindari duplikasi
combined = pd.concat(
    [old_df, new_df],
    ignore_index=True
)

combined = combined.drop_duplicates(
    subset=[
        "Country_Code",
        "Year",
        "Indicator_Code"
    ],
    keep="last"
)

# Simpan setelah validasi berhasil
combined.to_csv(
    DATA_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\nGDP growth Indonesia berhasil diperoleh!")
print(new_df.to_string(index=False))
print("\nTotal baris dataset:", len(combined))
print("Dataset berhasil diperbarui.")
