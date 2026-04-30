# 🎬 DVDRental — Film Profile & Characteristics Dashboard

Dashboard Streamlit untuk analisis karakteristik film dari database DVDRental PostgreSQL.

---

## ⚙️ Setup & Cara Menjalankan

### 1. Buat virtual environment
```bash
mkdir dvdrental_streamlit
cd dvdrental_streamlit
python -m venv venv
```

### 2. Aktivasi venv
```bash
# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Konfigurasi database
Edit file `db.py`, ganti bagian ini:
```python
"postgresql+psycopg2://postgres:your_password@localhost:5432/dvdrental"
```
Sesuaikan:
- `your_password` → password PostgreSQL kamu
- `dvdrental` → nama database (default: dvdrental)

### 5. Jalankan app
```bash
streamlit run app.py
```

Buka browser: **http://localhost:8501**

---

## 📁 Struktur Project

```
dvdrental_streamlit/
├── venv/
├── app.py               ← Entry point, navigasi halaman
├── db.py                ← Koneksi PostgreSQL
├── requirements.txt
├── README.md
└── pages/
    ├── 1_film_profile.py   ← Dashboard utama (Orang 1)
    └── 2_about.py          ← Halaman about
```

---

## 📊 Fitur Dashboard

- **4 Query SQL** dari breakdown analisis
- **Sidebar filter** — rating, durasi, harga sewa
- **KPI metrics** — ringkasan statistik database
- **4 Tab** — satu per query
- **Chart interaktif** menggunakan Plotly
- **Tabel expandable** untuk lihat raw data
- **Insight box** di setiap tab

---

## 🗂️ Tabel Database yang Digunakan
- `film` · `inventory` · `rental`
