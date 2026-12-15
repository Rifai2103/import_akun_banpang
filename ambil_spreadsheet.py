import pandas as pd
import requests
import re
from docx import Document

SPREADSHEET_ID = "1DkSFToxEwoO9MkPWLb_O9Z6hyvqNbHs0RID4XSPBX-M"
GID = "1569699139"

URL_SPREADSHEET = (
    f"https://docs.google.com/spreadsheets/d/"
    f"{SPREADSHEET_ID}/export?format=csv&gid={GID}"
)

API_URL = (
    "https://banpang.bulog.co.id/api/management/"
    "akun-lapangan?&rows=100&offset=0&status=is_not_deleted"
)

print("==============================================")
print("MENGAMBIL DATA GOOGLE SPREADSHEET")
print("==============================================")

df = pd.read_csv(URL_SPREADSHEET)

print("Jumlah data :", len(df))

# Bersihkan nama kolom
df.columns = df.columns.str.strip()

print("\nSEMUA KOLOM SPREADSHEET:")
print(df.columns.tolist())


# Bersihkan email
df["Email Address"] = (
    df["Email Address"]
    .astype(str)
    .str.strip()
    .str.lower()
)

print("Email unik   :", df["Email Address"].nunique())


# =========================================================
# 4. TAMPILKAN PEMBUAT AKUN
# =========================================================

print("\n==============================================")
print("PEMBUAT AKUN")
print("==============================================")

if "PEMBUAT AKUN" in df.columns:
    print(
        df["PEMBUAT AKUN"]
        .fillna("KOSONG")
        .astype(str)
        .str.strip()
        .value_counts()
    )


# =========================================================
# 5. AMBIL SEMUA AKUN YANG SUDAH ADA DI BANPANG
# =========================================================

print("\n==============================================")
print("MENGAMBIL AKUN BANPANG")
print("==============================================")

session = requests.Session()

headers = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json",
    "Referer": "https://banpang.bulog.co.id/",
    "Cookie": "aliyungf_tc=80541534ad6e22ee4f6b0d0ccea7ca430ca79399c8243b6c5b1be231e7781f77; __Host-authjs.csrf-token=e70e7e831006ef288a4f71c11c8f462564d222757cb82ecb5e27516ae4422342%7C742fbcec61887d93e7ce218918acbaa75530d49bb5425ce959b5e65cd6cafda3; __Secure-authjs.callback-url=https%3A%2F%2Flocalhost%3A80; acw_tc=0a0b047417870207791525685e0068d9cb81f590bfa87fc7df1b2e34a422af; __Secure-authjs.session-token=eyJhbGciOiJkaXIiLCJlbmMiOiJBMjU2Q0JDLUhTNTEyIiwia2lkIjoiMTZPYXozeXhTekVhOWJwZVdzdEx6RlFDZUVWYjUxSlpadjQxd3pEdW5BbzN2SnBFaEJnTTdqSTYxSXBQaFNtd09yMUt2Ui0tY09KVkVTcVFmeWpDX1EifQ..iSzwDXiF3JBOYhVoGxPzVA.DYAZ-uJjz8XwNYMD41EqJH7_G2p4a0q_rzK5hjvkFevkoVXjCiJO82noJxrwW0P0NNeGzkab_FKRw-tBp5RqVSU--V21Z8vmAa-PrElUJSmxXQxpcASIk8AjFW53jkEcVWm4fVxTotiMIMUuqDz-FgLBPzioTdfRsYmjgsszEf2xneYZ7CDjuim6YXSkHv1RzZ9c-M7Gz9MBNGGm2H7yATBKuDi85DATtJqYTBccZIANKVcyBeCLoFHhhcE_fvOhG5FBTy0MdZOBdw8uvB3uTQ.RvTgHvFcee3RkKESeMN8txh2muZyjkCzpteA6Nlcsl4"
}

# Jumlah data setiap request
ROWS = 100

# Mulai dari data pertama
offset = 0

# Menyimpan semua akun
semua_akun_banpang = []

# Total akun dari API
total_api = None


while True:

    params = {
        "rows": ROWS,
        "offset": offset,
        "status": "is_not_deleted"
    }

    try:

        response = session.get(
            "https://banpang.bulog.co.id/api/management/akun-lapangan",
            params=params,
            headers=headers,
            timeout=30
        )

        print(
            f"Offset {offset} | "
            f"Status API : {response.status_code}"
        )

        response.raise_for_status()

        data = response.json()

        results = data.get("results", [])

        # Ambil total akun dari API
        if total_api is None:
            total_api = data.get("count", 0)

        # Kalau tidak ada data lagi
        if not results:
            break

        # Tambahkan ke semua akun
        semua_akun_banpang.extend(results)

        print(
            f"  Diterima : {len(results)} | "
            f"Total terkumpul : {len(semua_akun_banpang)}"
        )

        # Pindah ke halaman berikutnya
        offset += ROWS

        # Kalau sudah mengambil semuanya
        if len(semua_akun_banpang) >= total_api:
            break

    except Exception as e:

        print("\nGAGAL MENGAMBIL DATA BANPANG")
        print("Error:", e)
        print("\nKemungkinan cookie/login sudah expired.")
        exit()


# =========================================================
# 6. HASIL PENGAMBILAN AKUN BANPANG
# =========================================================

print("\n==============================================")
print("HASIL PENGAMBILAN AKUN BANPANG")
print("==============================================")

print("Total akun menurut API     :", total_api)
print("Total akun yang diterima   :", len(semua_akun_banpang))

# =========================================================
# TEST DETAIL 1 AKUN
# =========================================================

akun_test = semua_akun_banpang[0]
id_test = akun_test.get("id")

print("\n==============================================")
print("TEST DETAIL 1 AKUN")
print("==============================================")
print("ID :", id_test)
try:
    detail_response = session.get(
        f"https://banpang.bulog.co.id/api/management/akun-lapangan/{id_test}",
        headers=headers,
        timeout=30
    )

    print("Status :", detail_response.status_code)

    detail_data = detail_response.json()

    print("\nDATA DETAIL:")
    print(detail_data)

    print("\nKEY YANG BERHUBUNGAN DENGAN HP/TELEPON:")

    def cari_key(obj, path=""):
        if isinstance(obj, dict):
            for key, value in obj.items():
                key_lower = str(key).lower()

                if any(k in key_lower for k in ["phone", "tel", "nomor", "hp", "mobile"]):
                    print(f"{path}{key} = {value}")

                cari_key(value, f"{path}{key}.")

        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                cari_key(item, f"{path}[{i}].")

    cari_key(detail_data)

except Exception as e:
    print("Gagal :", e)
    print("Gagal :", e)


# =========================================================
# 7. AMBIL EMAIL DAN NOMOR HP AKUN EXISTING
# =========================================================

print("\n==============================================")
print("MENGECEK EMAIL DAN NOMOR HP AKUN BANPANG")
print("==============================================")

email_existing = set()
nomor_hp_existing = set()


def bersihkan_nomor_hp(value):
    if pd.isna(value):
        return ""

    value = str(value).strip()

    # Hilangkan karakter selain angka
    value = "".join(c for c in value if c.isdigit())

    # Samakan format 08xxxxxxxx menjadi 628xxxxxxxx
    if value.startswith("08"):
        value = "62" + value[1:]

    return value


# ---------------------------------------------------------
# Ambil email dari hasil API
# ---------------------------------------------------------

for akun in semua_akun_banpang:

    email = akun.get("email")

    if email:
        email = str(email).strip().lower()
        email_existing.add(email)


# ---------------------------------------------------------
# AMBIL DETAIL AKUN UNTUK MENDAPATKAN NOMOR HP
# ---------------------------------------------------------

print("Mengambil nomor HP dari detail akun...")

for i, akun in enumerate(semua_akun_banpang, start=1):

    akun_id = akun.get("id")

    if not akun_id:
        continue

    try:

        detail_url = (
            f"https://banpang.bulog.co.id/"
            f"api/management/akun-lapangan/{akun_id}"
        )

        response_detail = session.get(
            detail_url,
            headers=headers,
            timeout=30
        )

        if response_detail.status_code != 200:
            print(
                f"  Gagal ID {akun_id} "
                f"| Status {response_detail.status_code}"
            )
            continue

        detail = response_detail.json()
        # -------------------------------------------------
        # Ambil data detail dari response API
        # -------------------------------------------------

        if isinstance(detail, dict):

            # Struktur API: results.nomor_hp
            if isinstance(detail.get("results"), dict):
                data_detail = detail["results"]

            # Cadangan kalau API menggunakan data
            elif isinstance(detail.get("data"), dict):
                data_detail = detail["data"]

            # Cadangan kalau API menggunakan result
            elif isinstance(detail.get("result"), dict):
                data_detail = detail["result"]

            else:
                data_detail = detail

        else:
            data_detail = {}

        # -------------------------------------------------
        # Coba beberapa nama field nomor HP
        # -------------------------------------------------

        nomor_hp = (
            data_detail.get("phone")
            or data_detail.get("phone_number")
            or data_detail.get("nomor_telepon")
            or data_detail.get("nomor_hp")
            or data_detail.get("no_hp")
            or data_detail.get("telephone")
            or data_detail.get("telp")
        )

        nomor_hp = bersihkan_nomor_hp(nomor_hp)

        if nomor_hp:
            nomor_hp_existing.add(nomor_hp)

        # Progress
        if i % 50 == 0 or i == len(semua_akun_banpang):
            print(
                f"  Progress : {i}/{len(semua_akun_banpang)} "
                f"| Nomor HP ditemukan : {len(nomor_hp_existing)}"
            )
        # -------------------------------------------------
        # Coba beberapa nama field nomor HP
        # -------------------------------------------------

        nomor_hp = (
            data_detail.get("phone")
            or data_detail.get("phone_number")
            or data_detail.get("nomor_telepon")
            or data_detail.get("nomor_hp")
            or data_detail.get("no_hp")
            or data_detail.get("telephone")
            or data_detail.get("telp")
        )

        nomor_hp = bersihkan_nomor_hp(nomor_hp)

        if nomor_hp:
            nomor_hp_existing.add(nomor_hp)

        # Progress
        if i % 50 == 0 or i == len(semua_akun_banpang):
            print(
                f"  Progress : {i}/{len(semua_akun_banpang)} "
                f"| Nomor HP ditemukan : {len(nomor_hp_existing)}"
            )

    except Exception as e:

        print(
            f"  Gagal mengambil detail ID {akun_id} : {e}"
        )


print("\nHASIL DATA EXISTING")
print("----------------------------------------------")
print("Email existing    :", len(email_existing))
print("Nomor HP existing :", len(nomor_hp_existing))


# =========================================================
# 8. CEK DUPLICATE EMAIL DAN NOMOR HP
# =========================================================

print("\n==============================================")
print("CEK DUPLICATE EMAIL + NOMOR HP")
print("==============================================")


# ---------------------------------------------------------
# Cari nama kolom nomor HP di spreadsheet
# ---------------------------------------------------------

kolom_nomor_hp = None

kemungkinan_kolom_hp = [
    "NOMOR HP",
    "Nomor HP",
    "Nomor Hp",
    "NO HP",
    "No HP",
    "NO. HP",
    "No. HP",
    "Nomor Telepon",
    "Nomor telephone",
    "No Telepon",
    "No. Telepon"
]

for nama_kolom in kemungkinan_kolom_hp:

    if nama_kolom in df.columns:
        kolom_nomor_hp = nama_kolom
        break


print("Kolom nomor HP spreadsheet :", kolom_nomor_hp)


# ---------------------------------------------------------
# Fungsi pengecekan
# ---------------------------------------------------------

# Set yang sudah terdaftar di Banpang.
# Sekaligus dipakai untuk mencegah duplikat di dalam Spreadsheet sendiri.
email_terpakai = set(email_existing)
hp_terpakai = set(nomor_hp_existing)


def cek_status(row):

    # ==========================================
    # CEK PEMBUAT AKUN
    # Kalau sudah terisi berarti sudah dibuat
    # ==========================================

    pembuat_akun = str(
        row.get("PEMBUAT AKUN", "")
    ).strip()

    if pembuat_akun and pembuat_akun.lower() != "nan":
        return "SKIP - AKUN SUDAH DIBUAT"


    # ==========================================
    # CEK EMAIL
    # Termasuk email yang sudah muncul sebelumnya
    # di Spreadsheet pada proses ini.
    # ==========================================

    email = str(
        row["Email Address"]
    ).strip().lower()

    if email and email != "nan" and email in email_terpakai:
        return "SKIP - EMAIL SUDAH ADA"


    # ==========================================
    # CEK NOMOR HP
    # Termasuk nomor HP yang sudah muncul sebelumnya
    # di Spreadsheet pada proses ini.
    # ==========================================

    nomor_hp = ""
    if kolom_nomor_hp:
        nomor_hp = bersihkan_nomor_hp(
            row[kolom_nomor_hp]
        )

        if nomor_hp and nomor_hp in hp_terpakai:
            return "SKIP - NOMOR HP SUDAH ADA"


    # ==========================================
    # BELUM ADA → SIAP IMPORT
    # ==========================================

    # Tandai email dan HP agar baris berikutnya
    # dengan nilai yang sama otomatis di-SKIP.
    if email and email != "nan":
        email_terpakai.add(email)

    if nomor_hp:
        hp_terpakai.add(nomor_hp)

    return "SIAP IMPORT"


# Jangan pakai df.apply di sini karena kita perlu mengingat
# email/nomor HP yang sudah lolos pada baris sebelumnya.
status_list = []
for _, row in df.iterrows():
    status_list.append(cek_status(row))

df["STATUS"] = status_list

# ==========================================
# SIMPAN 2 FILE EXCEL
# ==========================================

# 1. FILE LENGKAP - SEMUA DATA
df.to_excel(
    "hasil_cek_akun.xlsx",
    index=False
)

# =========================================================
# 2. FILE KHUSUS YANG SIAP DIIMPORT
#    FORMAT SESUAI TEMPLATE BANPANG
# =========================================================

df_siapt_import = df[
    df["STATUS"] == "SIAP IMPORT"
].copy()

# Buat dataframe baru sesuai template import
df_import = pd.DataFrame()

df_import["name"] = df_siapt_import["Nama"]
df_import["email"] = df_siapt_import["Email Address"]
df_import["nomor_hp"] = df_siapt_import[kolom_nomor_hp]

# Password masing-masing orang
# GANTI "PASSWORD" jika nama kolom password di spreadsheet berbeda
df_import["password"] = df_siapt_import["KATA SANDI ( BUAT KATA SANDI YANG KUAT DAN MUDAH DIINGAT UNTUK AKSES KE APLIKASI )"]

# Role
df_import["role"] = "PETUGAS_LAPANGAN"

# Entitas Kantor Cabang Indramayu
df_import["entitas_id"] = 168


# =========================================================
# WILAYAH - CARI KODE KECAMATAN DAN KELURAHAN
# DARI FILE KODE WILAYAH INDRAMAYU.DOCX
# =========================================================

WORD_WILAYAH = "KODE WILAYAH INDRAMAYU.docx"

print("\n==============================================")
print("MEMBACA KODE WILAYAH INDRAMAYU")
print("==============================================")

# ---------------------------------------------------------
# Baca seluruh isi Word
# ---------------------------------------------------------

document = Document(WORD_WILAYAH)

isi_word = "\n".join(
    paragraph.text
    for paragraph in document.paragraphs
)

print("File wilayah :", WORD_WILAYAH)
print("Jumlah karakter :", len(isi_word))


# ---------------------------------------------------------
# Ambil data wilayah dari isi Word
# ---------------------------------------------------------

pattern = re.compile(
    r'"kode_kecamatan"\s*:\s*"([^"]+)"'
    r'\s*,\s*'
    r'"nama_kecamatan"\s*:\s*"([^"]+)"'
    r'\s*,\s*'
    r'"kode_kelurahan"\s*:\s*"([^"]+)"'
    r'\s*,\s*'
    r'"nama_kelurahan"\s*:\s*"([^"]+)"',
    re.IGNORECASE
)

data_wilayah = pattern.findall(isi_word)

print("Data wilayah ditemukan :", len(data_wilayah))


# ---------------------------------------------------------
# Normalisasi nama wilayah
# ---------------------------------------------------------

def normalisasi_nama(value):
    if pd.isna(value):
        return ""

    value = str(value).strip().lower()

    # Hapus awalan wilayah
    value = re.sub(r"^(kec|kecamatan)\.?\s*", "", value)
    value = re.sub(r"^(desa|kelurahan|kel|kel\.)\.?\s*", "", value)

    # Hilangkan semua spasi
    value = re.sub(r"\s+", "", value)

    # Hilangkan tanda baca/simbol
    value = re.sub(r"[^a-z0-9]", "", value)

    return value


# ---------------------------------------------------------
# Buat dictionary:
# (kecamatan, desa) -> kode
# ---------------------------------------------------------

wilayah_map = {}

for (
    kode_kecamatan,
    nama_kecamatan,
    kode_kelurahan,
    nama_kelurahan
) in data_wilayah:

    key = (
        normalisasi_nama(nama_kecamatan),
        normalisasi_nama(nama_kelurahan)
    )

    wilayah_map[key] = {
        "kode_kecamatan": kode_kecamatan,
        "kode_kelurahan": kode_kelurahan
    }


print("Mapping wilayah :", len(wilayah_map))


# --------------------------------------------------
# Alias nama desa dari spreadsheet
# --------------------------------------------------
ALIAS_KECAMATAN = {
    "jutinuyat": "juntinyuat",
    "leles": "lelea",
    "terisi": "trisi",
    "inndramayu": "indramayu",
    "jatubarang": "jatibarang",
}

ALIAS_WILAYAH = {
    ("terisi", "karangasem"): ("trisi", "karangasem"),
    ("terisi", "manggungan"): ("trisi", "manggungan"),
    ("terisi", "jatimunggul"): ("trisi", "jatimunggul"),

    ("jatubarang", "krasak"): ("jatibarang", "krasak"),

    ("indramayu", "anjatan"): ("anjatan", "anjatan"),
    ("inndramayu", "tambak"): ("indramayu", "tambak"),

    ("widasari", "ujungpendokjaya"): ("widasari", "ujungpondokjaya"),
    ("lelea", "telagasarin"): ("lelea", "tegalasari"),
}

ALIAS_DESA = {
    "telagasari": "tegalasari",
    "sambimaya": "sambirmaya",
    "bangkalanilir": "bangkaloailir",
    "juntinyuat": "juntunyuat",
    "lobener": "lohbener",

    "karangasem": "karangasem",
    "manggungan": "manggungan",
    "jatimunggul": "jatimunggul",
    "krasak": "krasak",
    "ujungpendokjaya": "ujungpondokjaya",
    "telagasarin": "tegalasari",
    "tambak": "tambak",
    "anjatan": "anjatan",

    "patrolbloktiben": "patrol",
    "dusunwelini": "patrol",
    "welini": "patrol",
    "cantigikulonblokkidul": "cantigikulon",
}
# ---------------------------------------------------------
# Cari kode berdasarkan Kecamatan + Desa spreadsheet
# ---------------------------------------------------------

def cari_kode_wilayah(row):

    kecamatan = normalisasi_nama(
        row.get("Kecamatan", "")
    )

    kecamatan = ALIAS_KECAMATAN.get(kecamatan, kecamatan)

    desa = normalisasi_nama(
        row.get("Desa", "")
    )

    # Gunakan nama alias jika tersedia
    desa = ALIAS_DESA.get(desa, desa)

    # Gunakan alias khusus Kecamatan + Desa
    kecamatan, desa = ALIAS_WILAYAH.get(
    (kecamatan, desa),
    (kecamatan, desa)
    )

    # ---------------------------------------------
    # Percobaan 1: Kecamatan + Desa persis
    # ---------------------------------------------
    key = (kecamatan, desa)

    hasil = wilayah_map.get(key)

    if hasil:
        return pd.Series([
            hasil["kode_kecamatan"],
            hasil["kode_kelurahan"]
        ])

    # ---------------------------------------------
    # Percobaan 2: cari berdasarkan kecamatan
    # dan nama desa yang mengandung satu sama lain
    # ---------------------------------------------
    for (kec_map, desa_map), data in wilayah_map.items():

        if kec_map != kecamatan:
            continue

        # Sama persis
        if desa == desa_map:
            return pd.Series([
                data["kode_kecamatan"],
                data["kode_kelurahan"]
            ])

        # Salah satu mengandung yang lain
        if desa in desa_map or desa_map in desa:
            return pd.Series([
                data["kode_kecamatan"],
                data["kode_kelurahan"]
            ])

    # ---------------------------------------------
    # Tidak ditemukan
    # ---------------------------------------------
    print(
        f"WILAYAH TIDAK DITEMUKAN | "
        f"Kecamatan: {kecamatan} | "
        f"Desa: {desa}"
    )

    return pd.Series(["", ""])


df_import[
    ["kode_kecamatan", "kode_kelurahan"]
] = df_siapt_import.apply(
    cari_kode_wilayah,
    axis=1
)

# ---------------------------------------------------------
# Provinsi dan Kabupaten
# ---------------------------------------------------------

df_import["kode_provinsi"] = "32"
df_import["kode_kabupaten"] = "32.12"

# ---------------------------------------------------------
# SIMPAN HASIL SIAP IMPORT
# ---------------------------------------------------------

# Excel untuk pengecekan
df_import.to_excel(
    "siap_import.xlsx",
    index=False
)

# CSV untuk langsung di-upload ke Banpang
df_import.to_csv(
    "siap_import.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print()
print("==============================================")
print("FILE SIAP IMPORT")
print("==============================================")
print(f"Excel : siap_import.xlsx")
print(f"CSV   : siap_import.csv")
print(f"Jumlah data : {len(df_import)}")
print()
print("CSV sudah dibuat dengan separator ';'")

print("\n==============================================")
print("SELESAI")
print("==============================================")
print(f"File lengkap       : hasil_cek_akun.xlsx")
print(f"File siap import   : siap_import.xlsx")
print(f"Jumlah siap import : {len(df_siapt_import)}")

# =========================================================
# HITUNG HASIL
# =========================================================

jumlah_skip_email = (
    df["STATUS"] == "SKIP - EMAIL SUDAH ADA"
).sum()

jumlah_skip_hp = (
    df["STATUS"] == "SKIP - NOMOR HP SUDAH ADA"
).sum()

jumlah_import = (
    df["STATUS"] == "SIAP IMPORT"
).sum()


print("\nHASIL CEK")
print("----------------------------------------------")
print("Skip karena email sudah ada :", jumlah_skip_email)
print("Skip karena nomor HP ada    :", jumlah_skip_hp)
print("Siap import                 :", jumlah_import)


# =========================================================
# 9. HASIL
# =========================================================

jumlah_skip = (
    df["STATUS"] == "SKIP - SUDAH ADA"
).sum()

jumlah_import = (
    df["STATUS"] == "SIAP IMPORT"
).sum()


print("Sudah ada / SKIP :", jumlah_skip)
print("Belum ada        :", jumlah_import)


# =========================================================
# 10. TAMPILKAN DATA YANG AKAN DIIMPORT
# =========================================================

print("\n==============================================")
print("DATA YANG SIAP DIIMPORT")
print("==============================================")

kolom_tampil = [
    "Nama",
    "Email Address",
    kolom_nomor_hp,
    "PEMBUAT AKUN",
    "STATUS"
]

kolom_tampil = [
    kolom for kolom in kolom_tampil
    if kolom and kolom in df.columns
]

print(
    df[df["STATUS"] == "SIAP IMPORT"][kolom_tampil]
    .head(20)
    .to_string(index=False)
)


# =========================================================
# 11. SIMPAN HASIL
# =========================================================

OUTPUT_FILE = "hasil_cek_akun.xlsx"

df.to_excel(
    OUTPUT_FILE,
    index=False
)

print("\n==============================================")
print("SELESAI")
print("==============================================")
print("File hasil :", OUTPUT_FILE)