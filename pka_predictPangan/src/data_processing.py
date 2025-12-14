import pandas as pd
import numpy as np

def load_raw(path_csv):
    """
    Memuat file CSV hasil download dari BI.
    Format: Komoditas berulang dengan Tanggal dan Harga di baris berikutnya.
    """
    df = pd.read_csv(path_csv)
    
    # Forward fill komoditas yang kosong (gunakan ffill() bukan fillna(method='ffill'))
    df['Komoditas'] = df['Komoditas'].ffill()
    
    # Clean harga: hapus koma, konversi ke numeric
    df['Harga'] = df['Harga'].astype(str).str.strip()
    df['Harga'] = df['Harga'].replace({'-': np.nan, '': np.nan})
    df['Harga'] = df['Harga'].str.replace(',', '').str.replace(' ', '')
    df['Harga'] = pd.to_numeric(df['Harga'], errors='coerce')
    
    # Parse tanggal dengan format BI (DD/ MM/ YYYY)
    df['Tanggal'] = pd.to_datetime(df['Tanggal'], format='%d/ %m/ %Y', errors='coerce')
    
    # Hapus baris dengan Tanggal atau Harga yang invalid
    df = df.dropna(subset=['Tanggal', 'Harga', 'Komoditas'])
    df = df.drop_duplicates(subset=['Komoditas', 'Tanggal'], keep='first')
    
    return df.reset_index(drop=True)


def preprocess_monthly(df_raw, commodity_name):
    """
    Mengambil satu komoditas dan mengubah data harian menjadi bulanan
    dengan rata-rata harga per bulan.
    """
    df = df_raw[df_raw['Komoditas'] == commodity_name].copy()
    
    if len(df) == 0:
        return pd.DataFrame(columns=['Tanggal', 'price'])
    
    df = df.sort_values('Tanggal')
    df = df.set_index('Tanggal')

    # Resample ke bulanan (gunakan 'ME' untuk month end, sesuai pandas terbaru)
    monthly = df['Harga'].resample('ME').mean().reset_index()
    monthly = monthly.rename(columns={'Harga': 'price'})

    return monthly


def save_processed(df, path_csv):
    from pathlib import Path
    Path(path_csv).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path_csv, index=False)
