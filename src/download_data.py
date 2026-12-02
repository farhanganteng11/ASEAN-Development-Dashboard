
import requests
import pandas as pd
from pathlib import Path
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# ==========================================
# 1. KONFIGURASI PROYEK
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

START_YEAR = 2015
END_YEAR = 2024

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

indicators = {
    "NY.GDP.PCAP.CD": "GDP_per_capita",
    "NY.GDP.MKTP.KD.ZG": "GDP_growth",
    "FP.CPI.TOTL.ZG": "Inflation",
    "SP.POP.TOTL": "Population",
    "SP.DYN.LE00.IN": "Life_expectancy",
    "IT.NET.USER.ZS": "Internet_users"
}

# ==========================================
# 2. PERSIAPAN SESSION DAN RETRY
# ==========================================

session = requests.Session()

retry_strategy = Retry(
    total=5,
    connect=5,
    read=5,
    backoff_factor=2,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"]
)

adapter = HTTPAdapter(max_retries=retry_strategy)

session.mount("https://", adapter)

session.headers.update({
    "User-Agent": "ASEAN-Development-Dashboard/1.0"
})

# ==========================================
# 3. PENGAMBILAN DATA
# ==========================================

country_codes = ";".join(countries.keys())

records = []

print("=" * 55)
print("ASEAN DEVELOPMENT INSIGHTS")
print("Pengambilan Data World Bank")
print("=" * 55)

for indicator_code, indicator_name in indicators.items():

    print(f"\nMengambil indikator: {indicator_name}")

    url = (
        "https://api.worldbank.org/v2/country/"
        f"{country_codes}/indicator/{indicator_code}"
    )

    params = {
        "date": f"{START_YEAR}:{END_YEAR}",
        "format": "json",
        "per_page": 2000
    }

    try:
        response = session.get(
            url,
            params=params,
            timeout=(20, 120)
        )

        response.raise_for_status()

        result = response.json()

        if not isinstance(result, list) or len(result) < 2:
            print("Respons API tidak sesuai format.")
            continue

        metadata = result[0]
        data = result[1] or []

        print(
            f"Data diterima: {len(data)} baris "
            f"(halaman {metadata.get('pages', 1)})"
        )

        # Periksa kemungkinan pagination
        total_pages = metadata.get("pages", 1)

        for page in range(2, total_pages + 1):

            page_params = params.copy()
            page_params["page"] = page

            page_response = session.get(
                url,
                params=page_params,
                timeout=(20, 120)
            )

            page_response.raise_for_status()

            page_result = page_response.json()

            if isinstance(page_result, list) and len(page_result) > 1:
                data.extend(page_result[1] or [])

        for item in data:

            country_code = item.get("countryiso3code")
            country_name = countries.get(country_code)

            if country_name is None:
                continue

            records.append({
                "Country_Code": country_code,
                "Country": country_name,
                "Year": int(item["date"]),
                "Indicator_Code": indicator_code,
                "Indicator": indicator_name,
                "Value": item["value"]
            })

        print(f"Berhasil: {indicator_name}")

    except requests.exceptions.RequestException as error:
        print(f"GAGAL: {indicator_name}")
        print(f"Keterangan: {error}")

    except (ValueError, KeyError, TypeError) as error:
        print(f"Kesalahan pengolahan respons: {error}")

# ==========================================
# 4. VALIDASI DAN PENYIMPANAN DATA
# ==========================================

if not records:
    raise RuntimeError(
        "\nTidak ada data berhasil diperoleh. "
        "Periksa koneksi internet atau coba kembali nanti."
    )

df = pd.DataFrame(records)

df = df.sort_values(
    by=["Country", "Year", "Indicator"]
).reset_index(drop=True)

output_file = DATA_DIR / "asean_development.csv"

df.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

# ==========================================
# 5. LAPORAN HASIL PENGAMBILAN DATA
# ==========================================

print("\n" + "=" * 55)
print("PENGAMBILAN DATA SELESAI")
print("=" * 55)

print(f"Total baris data : {len(df)}")
print(f"Jumlah negara    : {df['Country'].nunique()}")
print(f"Jumlah indikator : {df['Indicator'].nunique()}")

print("\nJumlah data per indikator:")
print(df.groupby("Indicator").size())

print("\nJumlah nilai kosong per indikator:")
print(
    df.groupby("Indicator")["Value"]
    .apply(lambda x: x.isna().sum())
)

print(f"\nDataset tersimpan di:\n{output_file}")

print("\nContoh data:")
print(df.head(10).to_string(index=False))
