"""
clean_pln_data.py
==================
Audit + pembersihan data "sample data PLN.xlsx" agar siap dipakai di dashboard.
Alur: RAW DATA -> QUALITY REPORT -> CLEANING -> OUTPUT

Kolom data: thbllap, unitupi, nama_upi, unitap, nama_ap, unitup, nama_up,
nama_pelanggan, alamat, idpel, nik, npwp, tarif, daya, sumber_lap, pemkwh,
rpptl, layanan, label, id_run, kd_keperluan, jenis_keperluan, source_path,
tahun, bulan, bda_periode, desil_nasional, nomor_sk, periode_sk

Output:
  - sample data PLN_clean.xlsx  -> data bersih siap dashboard
  - data_quality_report.txt     -> laporan audit sebelum cleaning
  - cleaning_log.txt            -> log proses cleaning

Cara pakai: python clean_pln_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

# ------------------------------------------------------------------
# KONFIGURASI
# ------------------------------------------------------------------
BASE_DIR = Path(r"C:\Users\LENOVO\Downloads\Lamaran\PT Dwara Artha Digital\Latihan")
INPUT_FILE = BASE_DIR / "sample data PLN.xlsx"
OUTPUT_FILE = BASE_DIR / "sample data PLN_clean.xlsx"
REPORT_FILE = BASE_DIR / "data_quality_report.txt"
LOG_FILE = BASE_DIR / "cleaning_log.txt"

# Kolom identifier/kode -> wajib teks (bukan angka), supaya tidak berubah
# jadi notasi ilmiah dan tidak error kalau tipe campuran angka+huruf
# (contoh nyata di data ini: unitap = '22BJM', kd_keperluan = 'Z0253').
ID_COLUMNS_AS_STRING = [
    "idpel", "nik", "npwp", "kd_keperluan", "id_run",
    "unitupi", "unitap", "unitup", "nomor_sk",
]
TEXT_COLUMNS = [
    "nama_upi", "nama_ap", "nama_up", "nama_pelanggan", "alamat",
    "tarif", "sumber_lap", "layanan", "label",
    "jenis_keperluan", "source_path",
]
NUMERIC_COLUMNS = ["daya", "pemkwh", "rpptl", "tahun", "bulan", "desil_nasional"]

# Grain data: 1 baris = 1 pelanggan + 1 periode + 1 jenis transaksi
DUPLICATE_KEY = ["idpel", "thbllap", "sumber_lap"]
DATE_ONLY_COLUMNS = ["thbllap", "bda_periode"]


def log(messages, text):
    print(text)
    messages.append(text)


def load_data(path):
    df = pd.read_excel(path, dtype=str)
    df.columns = [c.strip().lower() for c in df.columns]
    return df


def fix_scientific_notation(series):
    """Ubah nilai bernotasi ilmiah (mis. '1.7E+11') jadi teks angka utuh."""
    s = series.fillna("")
    mask_sci = s.str.contains(r"[eE]\+", na=False)
    if mask_sci.any():
        s = s.copy()
        s.loc[mask_sci] = s.loc[mask_sci].astype(float).apply(lambda x: f"{x:.0f}")
    return s.replace({"": np.nan})


# ------------------------------------------------------------------
# DATA QUALITY REPORT (sebelum cleaning)
# ------------------------------------------------------------------
def build_quality_report(df):
    rep = []
    n = len(df)

    rep += ["=" * 60, "DATA QUALITY REPORT - sample data PLN.xlsx", "=" * 60]
    rep.append(f"Total baris  : {n}")
    rep.append(f"Total kolom  : {len(df.columns)}")
    if "thbllap" in df.columns:
        periods = sorted(df["thbllap"].dropna().unique().tolist())
        if periods:
            rep.append(f"Periode      : {periods[0]} s/d {periods[-1]}")

    rep += ["", "-" * 60, "MISSING VALUE PER KOLOM", "-" * 60]
    missing = {c: df[c].isna().sum() for c in df.columns if df[c].isna().sum() > 0}
    if missing:
        for col, miss in missing.items():
            rep.append(f"- {col:<20s}: {miss:>6d}  ({miss / n * 100:5.1f}%)")
    else:
        rep.append("(tidak ada missing value)")

    rep += ["", "-" * 60, "DUPLICATE", "-" * 60]
    rep.append(f"- Duplicate exact row: {df.duplicated().sum()}")
    key_cols = [c for c in DUPLICATE_KEY if c in df.columns]
    if len(key_cols) == len(DUPLICATE_KEY):
        rep.append(f"- Duplicate berdasarkan key {key_cols}: "
                    f"{df.duplicated(subset=key_cols, keep=False).sum()}")

    rep += ["", "-" * 60, "NOTASI ILMIAH / TIPE CAMPURAN PADA KOLOM IDENTIFIER", "-" * 60]
    for col in ID_COLUMNS_AS_STRING:
        if col not in df.columns:
            continue
        n_sci = df[col].fillna("").str.contains(r"[eE]\+", na=False).sum()
        if n_sci > 0:
            rep.append(f"- {col:<15s}: {n_sci} nilai notasi ilmiah (akan diperbaiki)")

    rep += ["", "-" * 60, "KONSISTENSI KODE WILAYAH (1 kode harus -> 1 nama)", "-" * 60]
    for code_col, name_col in [("unitupi", "nama_upi"), ("unitap", "nama_ap"), ("unitup", "nama_up")]:
        if code_col not in df.columns or name_col not in df.columns:
            continue
        grp = df.dropna(subset=[code_col, name_col]).groupby(code_col)[name_col].nunique()
        bad = grp[grp > 1]
        rep.append(f"- {code_col}: {'konsisten' if bad.empty else f'{len(bad)} kode tidak konsisten'}")

    rep += ["", "-" * 60, "KONSISTENSI thbllap VS bulan", "-" * 60]
    if "thbllap" in df.columns and "bulan" in df.columns:
        m1 = pd.to_numeric(df["thbllap"].astype(str).str[4:6], errors="coerce")
        m2 = pd.to_numeric(df["bulan"], errors="coerce")
        rep.append(f"- Baris tidak konsisten: {((m1 != m2) & m1.notna() & m2.notna()).sum()}")

    rep += ["", "-" * 60, "NILAI TIDAK MASUK AKAL & OUTLIER (IQR)", "-" * 60]
    if "pemkwh" in df.columns:
        kwh = pd.to_numeric(df["pemkwh"], errors="coerce")
        rep.append(f"- pemkwh negatif: {(kwh < 0).sum()}, pemkwh = 0: {(kwh == 0).sum()}")
    if "daya" in df.columns:
        rep.append(f"- daya <= 0: {(pd.to_numeric(df['daya'], errors='coerce') <= 0).sum()}")
    for col in ["pemkwh", "rpptl"]:
        if col not in df.columns:
            continue
        vals = pd.to_numeric(df[col], errors="coerce").dropna()
        if vals.empty:
            continue
        q1, q3 = vals.quantile([0.25, 0.75])
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        n_out = ((vals < lower) | (vals > upper)).sum()
        rep.append(f"- Outlier {col}: {n_out} baris di luar rentang wajar ({lower:.0f}-{upper:.0f})")

    return "\n".join(rep)


# ------------------------------------------------------------------
# CLEANING
# ------------------------------------------------------------------
def clean_id_columns(df, log_msgs):
    for col in ID_COLUMNS_AS_STRING:
        if col not in df.columns:
            continue
        df[col] = df[col].astype(str).str.strip().replace({"nan": np.nan, "": np.nan})
        df[col] = fix_scientific_notation(df[col])
    log(log_msgs, f"[INFO] Kolom identifier dipaksa jadi teks: {ID_COLUMNS_AS_STRING}")
    return df


def clean_npwp(df, log_msgs):
    """NPWP asli 14-16 digit -- nilai '0' bukan NPWP valid, disamakan kosong."""
    if "npwp" not in df.columns:
        return df
    n_zero = (df["npwp"] == "0").sum()
    df.loc[df["npwp"] == "0", "npwp"] = np.nan
    if n_zero:
        log(log_msgs, f"[INFO] {n_zero} nilai npwp='0' disamakan dengan kosong")
    return df


def clean_desil_nasional(df, log_msgs):
    """Desil nasional resminya 1-10 -- nilai 0 bukan kelompok valid, disamakan kosong."""
    if "desil_nasional" not in df.columns:
        return df
    desil_num = pd.to_numeric(df["desil_nasional"], errors="coerce")
    n_zero = (desil_num == 0).sum()
    df.loc[desil_num == 0, "desil_nasional"] = np.nan
    if n_zero:
        log(log_msgs, f"[INFO] {n_zero} nilai desil_nasional=0 disamakan dengan kosong")
    return df


def clean_text_columns(df, log_msgs):
    for col in TEXT_COLUMNS:
        if col not in df.columns:
            continue
        df[col] = df[col].astype(str).str.strip().str.upper().replace({"NAN": np.nan, "": np.nan})
    log(log_msgs, f"[INFO] {len(TEXT_COLUMNS)} kolom teks dirapikan (trim + uppercase)")
    return df


def clean_numeric_columns(df, log_msgs):
    for col in NUMERIC_COLUMNS:
        if col not in df.columns:
            continue
        df[col] = df[col].astype(str).str.replace(r"[^\d\.\-]", "", regex=True).replace({"": np.nan})
        df[col] = pd.to_numeric(df[col], errors="coerce")
    log(log_msgs, f"[INFO] Kolom numerik dikonversi: {NUMERIC_COLUMNS}")
    return df


def clean_date_columns(df, log_msgs):
    if "bda_periode" in df.columns:
        df["bda_periode"] = pd.to_datetime(df["bda_periode"], errors="coerce")

    if "thbllap" in df.columns:
        df["thbllap"] = pd.to_datetime(df["thbllap"].astype(str).str.strip(), format="%Y%m", errors="coerce")
    log(log_msgs, "[INFO] 'bda_periode' & 'thbllap' diubah ke tipe tanggal")
    return df


def clean_periode_sk(df, log_msgs):
    """periode_sk berisi teks 'SK DEC 2024', BUKAN tanggal utuh -- jangan
    dipaksa datetime (isinya bisa hilang semua). Cukup dirapikan sebagai teks."""
    if "periode_sk" not in df.columns:
        return df
    df["periode_sk"] = df["periode_sk"].astype(str).str.strip().replace({"nan": np.nan, "": np.nan})
    log(log_msgs, "[INFO] Kolom 'periode_sk' dirapikan (tetap teks)")
    return df


def clean_nomor_sk(df, log_msgs):
    if "nomor_sk" not in df.columns:
        return df
    df["nomor_sk"] = (
        df["nomor_sk"].astype(str).str.replace("\n", " ", regex=False)
        .str.replace(r"\s+", " ", regex=True).str.strip()
        .replace({"nan": np.nan, "": np.nan})
    )
    log(log_msgs, "[INFO] Kolom 'nomor_sk' dirapikan (newline & spasi ganda dihapus)")
    return df


def remove_exact_duplicates(df, log_msgs):
    before = len(df)
    df = df.drop_duplicates()
    log(log_msgs, f"[INFO] {before - len(df)} baris duplicate exact dihapus")
    return df


def format_date_columns_in_excel(path):
    """Kolom datetime ditulis pandas dengan jam (00:00:00) -- diformat
    ulang jadi tanggal saja."""
    import openpyxl

    wb = openpyxl.load_workbook(path)
    ws = wb.active
    header = [c.value for c in ws[1]]
    for col_name in DATE_ONLY_COLUMNS:
        if col_name not in header:
            continue
        col_idx = header.index(col_name) + 1
        for row in range(2, ws.max_row + 1):
            cell = ws.cell(row=row, column=col_idx)
            if cell.value is not None:
                cell.number_format = "YYYY-MM-DD"
    wb.save(path)


# ------------------------------------------------------------------
# MAIN
# ------------------------------------------------------------------
def main():
    log_msgs = []

    log(log_msgs, f"Membaca file: {INPUT_FILE}")
    df = load_data(INPUT_FILE)
    log(log_msgs, f"Jumlah baris awal: {len(df)}, jumlah kolom: {len(df.columns)}")

    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text(build_quality_report(df), encoding="utf-8")
    log(log_msgs, f"Data quality report disimpan di: {REPORT_FILE}")

    df = clean_id_columns(df, log_msgs)
    df = clean_npwp(df, log_msgs)
    df = clean_desil_nasional(df, log_msgs)
    df = clean_text_columns(df, log_msgs)
    df = clean_numeric_columns(df, log_msgs)
    df = clean_date_columns(df, log_msgs)
    df = clean_periode_sk(df, log_msgs)
    df = clean_nomor_sk(df, log_msgs)
    df = remove_exact_duplicates(df, log_msgs)

    log(log_msgs, f"Jumlah baris akhir: {len(df)}")
    df.to_excel(OUTPUT_FILE, index=False)
    format_date_columns_in_excel(OUTPUT_FILE)
    log(log_msgs, f"File hasil cleaning disimpan di: {OUTPUT_FILE}")

    LOG_FILE.write_text("\n".join(log_msgs), encoding="utf-8")


if __name__ == "__main__":
    main()
