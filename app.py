import json
import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, jsonify

# Agar MySQL ishlatmoqchi bolsangiz: pip install pymysql
try:
    import pymysql
    HAS_PYMYSQL = True
except ImportError:
    HAS_PYMYSQL = False

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = "juda_maxfiy_kalit_soz_hadiya_house"

# --- BIR NECHTA ADMIN QOSHISH MUMKIN ---
ADMINS = {
    "admin": "hadiya2026",
    "menejer": "hadiya2026",
}

DB_FILE = "database.json"

# Agar True qilsangiz, MySQL bazaga ulanadi (False bolsa database.json ishlaydi)
USE_MYSQL = False
MYSQL_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "hadiya_house",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor if HAS_PYMYSQL else None,
}

INITIAL_DATA = {
    "settings": {
        "site_title": "HADIYA HOUSE",
        "site_subtitle": "Original mahsi va aqlli elektron tasbehlar do‘koni",
        "badge1": "🚀 Toshkent: Yandex (1 soatda)",
        "badge2": "📦 Viloyatlar: BTS pochta",
        "card_number": "8600 1404 1551 2506",
        "card_owner": "Karimov Ibrohim",
        "tg_username": "hadiyahouseadmin",
        "phone": "+998988880292",
        "phone_display": "+998 98 888 02 92",
    },
    "products": [
        {
            "id": 1,
            "name": "Eshell Mahsisi",
            "price": 380000,
            "old_price": 450000,
            "discount_percent": 15,
            "image": "/static/eshell-mahsisi.jpg",
            "video_url": "",
            "features": [
                "100% tabiiy charm – oyoqni terlatmaydi va issiq saqlaydi",
                "Suv o‘tkazmaydi, qishda muzlatmaydi",
                "Mas’h tortishning barcha 7 shartiga javob beradi",
            ],
            "details_title": "Batafsil ma’lumot (7 shart)",
            "details": "1. Tahoratli holda kiyiladi.<br>2. Oyog‘ining to‘pig‘ini berkitadi.<br>3. Suv o‘tkazmaydigan darajada pishiq.<br>4. O‘zi bilan yurishga yaroqli.<br>5. Tashqi yordamsiz oyoqda turadi.<br>6. Qalin va mustahkam.<br>7. Halol manbadan olingan.",
            "variants": ["38 razmer", "39 razmer", "40 razmer", "41 razmer", "42 razmer", "43 razmer"],
        },
        {
            "id": 2,
            "name": "Aqlli Elektron Tasbeh",
            "price": 195000,
            "old_price": 240000,
            "discount_percent": 19,
            "image": "/static/aqlli-tasbeh.jpg",
            "video_url": "",
            "features": [
                "OLED ekran va barmoqqa taqiladigan qulay dizayn",
                "Zikr sanash, vibratsiya va 99 Alloh ismlari funksiyasi",
                "Bluetooth orqali telefon bilan sinxronlash",
            ],
            "details_title": "Texnik tavsifi",
            "details": "Batareya sig‘imi: 3–5 kungacha yetadi.<br>Zaryadlash: USB Type-C.<br>Ranglari: Qora, Zaytun, Jigarrang.",
            "variants": ["Qora", "Jigarrang", "Zaytun rang"],
        },
    ],
    "reviews": [
        {
            "id": 1,
            "author": "Azizbek Karimov",
            "location": "Toshkent",
            "product_name": "Eshell Mahsisi",
            "rating": 5,
            "comment": "Sifati juda zo‘r ekan, oyoqni issiq va qulay tutadi. 1 soatda yetkazib berishdi.",
            "approved": True,
        },
        {
            "id": 2,
            "author": "Madina Rasulova",
            "location": "Samarqand",
            "product_name": "Aqlli Elektron Tasbeh",
            "rating": 5,
            "comment": "Barmoqqa juda qulay o‘tiradi, ekrani tiniq ko‘rinadi. Sovg‘aga ham zo‘r tanlov.",
            "approved": True,
        },
    ],
}


def get_mysql_conn():
    return pymysql.connect(**MYSQL_CONFIG)


def init_mysql_if_needed():
    if not USE_MYSQL or not HAS_PYMYSQL:
        return
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS site_data (
                    id INT PRIMARY KEY,
                    payload LONGTEXT NOT NULL
                )
            """)
            cur.execute("SELECT id FROM site_data WHERE id = 1")
            if not cur.fetchone():
                cur.execute(
                    "INSERT INTO site_data (id, payload) VALUES (1, %s)",
                    (json.dumps(INITIAL_DATA, ensure_ascii=False),),
                )
        conn.commit()
    finally:
        conn.close()


def normalize_data(data):
    data.setdefault("settings", {})
    for k, v in INITIAL_DATA["settings"].items():
        data["settings"].setdefault(k, v)
    data.setdefault("products", [])
    for p in data["products"]:
        p.setdefault("old_price", 0)
        p.setdefault("discount_percent", 0)
        p.setdefault("variants", ["Standart"])
        p.setdefault("features", [])
        p.setdefault("details_title", "")
        p.setdefault("details", "")
        p.setdefault("image", "")
        p.setdefault("video_url", "")
    data.setdefault("reviews", [])
    for r in data["reviews"]:
        r.setdefault("author", "Mijoz")
        r.setdefault("location", "")
        r.setdefault("product_name", "")
        r.setdefault("rating", 5)
        r.setdefault("comment", "")
        r.setdefault("approved", True)
    return data


def load_db():
    if USE_MYSQL and HAS_PYMYSQL:
        init_mysql_if_needed()
        conn = get_mysql_conn()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT payload FROM site_data WHERE id = 1")
                row = cur.fetchone()
                if row:
                    return normalize_data(json.loads(row["payload"]))
        finally:
            conn.close()

    if not os.path.exists(DB_FILE):
        save_db(INITIAL_DATA)
        return normalize_data(json.loads(json.dumps(INITIAL_DATA)))
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return normalize_data(json.load(f))


def save_db(data):
    normalized = normalize_data(data)
    dumped = json.dumps(normalized, ensure_ascii=False, indent=2)

    with open(DB_FILE, "w", encoding="utf-8") as f:
        f.write(dumped)

    if USE_MYSQL and HAS_PYMYSQL:
        init_mysql_if_needed()
        conn = get_mysql_conn()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE site_data SET payload = %s WHERE id = 1",
                    (dumped,),
                )
            conn.commit()
        finally:
            conn.close()


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


@app.route("/")
def index():
    db = load_db()
    approved_reviews = [r for r in db["reviews"] if r.get("approved", True)]
    return render_template(
        "index.html",
        settings=db["settings"],
        products=db["products"],
        reviews=approved_reviews,
        is_admin=bool(session.get("admin_logged_in")),
        admin_user=session.get("admin_user", ""),
    )


@app.route("/api/reviews", methods=["POST"])
def submit_customer_review():
    payload = request.get_json(silent=True) or request.form
    author = str(payload.get("author", "")).strip() or "Xaridor"
    location = str(payload.get("location", "")).strip()
    product_name = str