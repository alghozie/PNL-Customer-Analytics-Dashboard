# PLN Customer Analytics Dashboard

Dashboard ini dikembangkan untuk menampilkan **analisis data pelanggan PLN** secara komprehensif dan interaktif. Dashboard menyajikan informasi mengenai jumlah pelanggan, konsumsi energi listrik, pendapatan, serta distribusi pelanggan berdasarkan wilayah dan kategori tarif.

Proses **data cleaning dan preparation** dilakukan menggunakan Python, sedangkan visualisasi dashboard dibuat menggunakan **Power BI**.

Dashboard dirancang untuk membantu pengguna dalam:
- Memantau jumlah pelanggan dan konsumsi energi listrik berdasarkan wilayah.
- Menganalisis pendapatan berdasarkan unit wilayah dan jenis layanan.
- Melihat distribusi konsumsi energi berdasarkan sektor pelanggan.
- Mengeksplorasi data pelanggan berdasarkan periode tagihan dan kategori tarif.

---

## Tujuan Proyek

- Menyajikan analisis data pelanggan PLN dalam bentuk dashboard yang informatif dan mudah dipahami.
- Menampilkan metrik utama seperti **total customers**, **total energy consumption (kWh)**, dan **total revenue**.
- Menganalisis distribusi pendapatan berdasarkan wilayah dan jenis layanan.
- Memberikan gambaran mengenai pola konsumsi energi dan karakteristik pelanggan di berbagai wilayah.

---

## Teknologi yang Digunakan

### 1. Data Cleaning & Preparation (Python)

Menggunakan library berikut:
- **Pandas**
- **NumPy**
- **OpenPyXL**

Tahapan pengolahan dan pembersihan data meliputi:
- Pemeriksaan dan identifikasi missing values.
- Pengecekan dan penghapusan duplicate records.
- Penanganan format data identifier seperti ID pelanggan, NIK, dan NPWP.
- Standardisasi dan perapian kolom teks.
- Konversi tipe data numerik dan tanggal.
- Pemeriksaan konsistensi data serta identifikasi nilai yang tidak wajar.
- Penyusunan data quality report dan cleaning log.

### 2. Dashboard Development (Power BI)

Elemen visual yang digunakan:
- **KPI Cards** (Total Customers, Total Energy Consumption, Total Revenue).
- **Donut Chart** (Revenue by Service Type).
- **Bar Chart** (Revenue by Region).
- **Bar Chart** (Energy Consumption by Customer Sector).
- **Data Visualization** (Customer and Revenue Distribution).
- **Interactive Filters** (Region, Billing Period, and Tariff Category).

---

## Fitur Utama Dashboard

### 1. Customer & Revenue Overview

Menampilkan metrik utama seperti:
- Total Customers.
- Total Energy Consumption (kWh).
- Total Revenue.

Visualisasi yang ditampilkan:
- Revenue by Region.
- Revenue by Service Type.
- Energy Consumption by Customer Sector.
- Customer Distribution.

### 2. Regional & Consumption Analysis

Analisis data pelanggan dan konsumsi energi meliputi:
- Perbandingan pendapatan antarwilayah.
- Distribusi pelanggan berdasarkan unit wilayah.
- Analisis konsumsi energi berdasarkan sektor pelanggan.
- Perbandingan data berdasarkan periode tagihan dan kategori tarif.

---

## Sumber Data

Dataset menggunakan file Excel (.xlsx) yang berisi informasi:
- Identitas dan informasi pelanggan.
- Data wilayah berdasarkan UPI, AP, dan UP.
- Informasi tarif dan daya listrik.
- Data konsumsi energi (kWh).
- Data pendapatan listrik (Rp).
- Informasi layanan dan jenis keperluan.
- Data periode pelaporan dan periode SK.
- Informasi desil nasional.

Data diproses dan dibersihkan menggunakan Python sebelum digunakan dalam Power BI.

---

## Insight yang Dihasilkan

Dashboard memberikan gambaran mengenai:
- Distribusi jumlah pelanggan berdasarkan wilayah.
- Perbandingan pendapatan listrik antarunit wilayah.
- Kontribusi masing-masing jenis layanan terhadap total pendapatan.
- Pola konsumsi energi listrik berdasarkan sektor pelanggan.
- Perbedaan karakteristik pelanggan berdasarkan kategori tarif dan periode tagihan.

---

## Cara Menggunakan Dashboard

Dashboard dapat dieksplorasi melalui Power BI dengan fitur:
- Filter berdasarkan wilayah.
- Pemilihan periode tagihan.
- Filter berdasarkan kategori tarif.
- Perbandingan pendapatan dan konsumsi energi.
- Eksplorasi distribusi pelanggan berdasarkan wilayah dan kategori layanan.

---

## Tampilan Dashboard
<img width="569" height="321" alt="PNL Customer Analytics Dashboard" src="https://github.com/user-attachments/assets/75ca9b11-bb40-49a5-8638-dadbdabd040f" />
