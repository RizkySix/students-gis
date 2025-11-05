from flask import Flask, render_template, request, redirect, url_for
import folium
import sqlite3
import requests

app = Flask(__name__)
DB_PATH = 'database/siswa.db'

# --- Inisialisasi database ---
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS siswa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            jenis_kelamin TEXT NOT NULL,
            alamat TEXT,
            latitude REAL,
            longitude REAL
        )
    ''')
    conn.commit()
    conn.close()

# --- Fungsi geocoding: alamat -> koordinat ---
import requests

def get_coordinates(address):
    try:
        key = "pk.7e9a0da70cfdd0efa79da17fe82788d5"
        url = f"https://us1.locationiq.com/v1/search"
        params = {
            "key": key,
            "q": address,
            "format": "json",
            "limit": 1
        }

        print(f"🔍 Mencari koordinat untuk: {address}")
        response = requests.get(url, params=params, timeout=20)
        print(f"Status HTTP: {response.status_code}")

        if response.status_code != 200:
            print(f"⚠️ Request gagal ({response.status_code}): {response.text}")
            return None, None

        data = response.json()

        # Debug tampilkan data mentah
        print("📦 Data dari LocationIQ:", data)

        if isinstance(data, list) and len(data) > 0:
            lat = float(data[0]["lat"])
            lon = float(data[0]["lon"])
            print(f"✅ Koordinat ditemukan: ({lat}, {lon})")
            return lat, lon
        else:
            print("⚠️ Tidak ada hasil untuk alamat ini.")
            return None, None

    except Exception as e:
        print("❌ Error geocoding:", type(e).__name__, "-", e)

    return None, None


# --- Halaman utama (peta) ---
@app.route('/')
def index():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT nama, jenis_kelamin, alamat, latitude, longitude FROM siswa")
    data = c.fetchall()
    conn.close()

    # Pusat peta (SDN 1 Kukuh)
    m = folium.Map(location=[-8.5169, 115.1335], zoom_start=15)
    print("all darta")
    print(data)
    
    for row in data:
        nama, jk, alamat, lat, lon = row
        if lat and lon:
            color = 'blue' if jk.lower() == 'laki-laki' else 'pink'
            popup_html = f"""
            <b>Nama:</b> {nama}<br>
            <b>Alamat:</b> {alamat}<br>
            <b>Jenis Kelamin:</b> {jk}
            """
            folium.Marker(
                location=[lat, lon],
                popup=folium.Popup(popup_html, max_width=250),
                icon=folium.Icon(color=color)
            ).add_to(m)

    m.save('templates/index.html')
    return render_template('index.html')

# --- Form tambah siswa ---
@app.route('/tambah', methods=['GET', 'POST'])
def tambah():
    if request.method == 'POST':
        nama = request.form['nama']
        jenis_kelamin = request.form['jenis_kelamin']
        alamat = request.form['alamat']
        lat = request.form['latitude']
        lon = request.form['longitude']

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "INSERT INTO siswa (nama, jenis_kelamin, alamat, latitude, longitude) VALUES (?, ?, ?, ?, ?)",
            (nama, jenis_kelamin, alamat, lat, lon)
        )
        conn.commit()
        conn.close()

        return redirect(url_for('index'))

    return render_template('form.html')

    if request.method == 'POST':
        nama = request.form['nama']
        jenis_kelamin = request.form['jenis_kelamin']
        alamat = request.form['alamat']

        # Otomatis ambil koordinat dari alamat
        lat, lon = get_coordinates(alamat)
        print("Check disini")
        print(lat, lon)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "INSERT INTO siswa (nama, jenis_kelamin, alamat, latitude, longitude) VALUES (?, ?, ?, ?, ?)",
            (nama, jenis_kelamin, alamat, lat, lon)
        )
        conn.commit()
        conn.close()

        return redirect(url_for('index'))

    return render_template('form.html')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
