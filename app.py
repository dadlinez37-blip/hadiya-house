import json
import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, jsonify

try:
    import pymysql
    HAS_PYMYSQL = True
except ImportError:
    HAS_PYMYSQL = False

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = "juda_maxfiy_kalit_soz_hadiya_house"

ADMINS = {
    "admin": "hadiya2026",
    "menejer": "hadiya2026",
}

DB_FILE = "database.json"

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
        "site_subtitle_ru": "Магазин оригинальных махси и умных электронных тасбихов",
        "badge1": "🚕 Toshkent: Yandex (1 soatda)",
        "badge1_ru": "🚕 Ташкент: Яндекс (за 1 час)",
        "badge2": "📦 Viloyatlar: BTS pochta",
        "badge2_ru": "📦 Регионы: почта BTS",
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
            "name_ru": "Кожаные махси Eshell",
            "price": 380000,
            "old_price": 0,
            "discount_percent": 0,
            "image": "/static/eshell-mahsisi.jpg",
            "video_url": "",
            "features": [
                "100% tabiiy charm — oyoqni terlatmaydi va issiq saqlaydi",
                "Suv o‘tkazmaydi, qishda muzlatmaydi",
                "Mas'h tortishning barcha 7 shartiga javob beradi",
            ],
            "features_ru": [
                "100% натуральная кожа — ноги не потеют и остаются в тепле",
                "Не пропускают воду и не промерзают зимой",
                "Соответствуют всем 7 условиям протирания (масха)",
            ],
            "details_title": "📋 Mas'h tortishning 7 sharti (Batafsil)",
            "details_title_ru": "📋 7 условий масха (Подробнее)",
            "details": "1. To‘piqni to‘liq yopadi.<br>2. Suv o‘tkazmaydi.<br>3. Bog‘ichsiz o‘zi tik turadi.<br>4. Qalin va mustahkam (6–8 km piyoda yurganda yirtilmaydi).<br>5. Tashqarisidan ichi ko‘rinmaydi.<br>6. Yirtig‘i yo‘q.<br>7. Old qismida mas'h tortishga yetarli yuza mavjud.",
            "details_ru": "1. Полностью закрывают щиколотку.<br>2. Не пропускают воду.<br>3. Самостоятельно держат форму без шнурков.<br>4. Плотные и прочные (выдерживают 6–8 км пешей ходьбы).<br>5. Не просвечивают снаружи.<br>6. Без разрывов и повреждений.<br>7. В передней части достаточно места для масха.",
            "variants": ["S (36–39)", "M (39–42)", "L (43–46)"],
            "variants_ru": ["S (36–39)", "M (39–42)", "L (43–46)"],
        },
        {
            "id": 2,
            "name": "Uzukli Elektron Tasbeh",
            "name_ru": "Умный электронный тасбих-кольцо",
            "price": 350000,
            "old_price": 0,
            "discount_percent": 0,
            "image": "/static/uzukli-elektron-tasbeh.png",
            "video_url": "",
            "features": [
                "Zikr sonini aniq hisoblaydi, vibratsiya bilan eslatadi",
                "Barmoqda yengil va bejirim turadi",
                "Ota-ona va yaqinlar uchun tayyor sovg‘abop qutida",
            ],
            "features_ru": [
                "Точно считает количество зикров и напоминает вибрацией",
                "Лёгкий и аккуратно сидит на пальце",
                "В готовой подарочной коробке для родителей и близких",
            ],
            "details_title": "✨ Qo‘shimcha qulayliklar (Batafsil)",
            "details_title_ru": "✨ Дополнительные удобства (Подробнее)",
            "details": "- Raqamli displey va zaryadlovchi keys.<br>- Suv tomchilariga chidamli korpus.<br>- Qora (klassik) va Rose Gold (nafis) ranglar mavjud.",
            "details_ru": "- Цифровой дисплей и зарядный кейс.<br>- Влагозащищённый корпус от брызг.<br>- Доступны цвета: Чёрный (классика) и Rose Gold (нежный).",
            "variants": [
                "Qora — 19", "Qora — 20", "Qora — 21", "Qora — 22", "Qora — 23",
                "Rose Gold — 17", "Rose Gold — 18", "Rose Gold — 19",
            ],
            "variants_ru": [
                "Чёрный — 19", "Чёрный — 20", "Чёрный — 21", "Чёрный — 22", "Чёрный — 23",
                "Rose Gold — 17", "Rose Gold — 18", "Rose Gold — 19",
            ],
        },
    ],
    "reviews": [
        {
            "id": 1,
            "author": "Azizbek Karimov",
            "location": "Toshkent",
            "location_ru": "Ташкент",
            "product_name": "Eshell Mahsisi",
            "product_name_ru": "Кожаные махси Eshell",
            "rating": 5,
            "comment": "Sifati juda zo‘r ekan, oyoqni issiq va qulay tutadi. 1 soatda yetkazib berishdi.",
            "comment_ru": "Качество отличное, ноги в тепле и комфорте. Доставили за 1 час.",
            "approved": True,
        },
        {
            "id": 2,
            "author": "Madina Rasulova",
            "location": "Samarqand",
            "location_ru": "Самарканд",
            "product_name": "Uzukli Elektron Tasbeh",
            "product_name_ru": "Умный электронный тасбих-кольцо",
            "rating": 5,
            "comment": "Barmoqqa juda qulay o‘tiradi, ekrani tiniq ko‘rinadi. Sovg‘aga ham zo‘r tanlov.",
            "comment_ru": "Очень удобно сидит на пальце, экран чёткий. Отличный вариант для подарка.",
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
        p.setdefault("name_ru", p.get("name", ""))
        p.setdefault("old_price", 0)
        p.setdefault("discount_percent", 0)
        p.setdefault("variants", ["Standart"])
        p.setdefault("variants_ru", list(p.get("variants", ["Стандарт"])))
        p.setdefault("features", [])
        p.setdefault("features_ru", list(p.get("features", [])))
        p.setdefault("details_title", "")
        p.setdefault("details_title_ru", p.get("details_title", ""))
        p.setdefault("details", "")
        p.setdefault("details_ru", p.get("details", ""))
        p.setdefault("image", "")
        p.setdefault("video_url", "")
    data.setdefault("reviews", [])
    for r in data["reviews"]:
        r.setdefault("author", "Mijoz")
        r.setdefault("location", "")
        r.setdefault("location_ru", r.get("location", ""))
        r.setdefault("product_name", "")
        r.setdefault("product_name_ru", r.get("product_name", ""))
        r.setdefault("rating", 5)
        r.setdefault("comment", "")
        r.setdefault("comment_ru", r.get("comment", ""))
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
    product_name = str(payload.get("product_name", "")).strip()
    comment = str(payload.get("comment", "")).strip()
    purchased_items = payload.get("purchased_items", [])
    lang = str(payload.get("lang", "uz")).strip()

    try:
        rating = max(1, min(5, int(payload.get("rating", 5) or 5)))
    except (ValueError, TypeError):
        rating = 5

    if not comment:
        err = "Пожалуйста, напишите текст отзыва!" if lang == "ru" else "Izoh matnini kiriting!"
        return jsonify({"ok": False, "error": err}), 400

    if not product_name and isinstance(purchased_items, list) and purchased_items:
        names = [str(x.get("name", "")).strip() for x in purchased_items if isinstance(x, dict) and x.get("name")]
        if names:
            product_name = ", ".join(dict.fromkeys(names))

    db = load_db()
    new_rid = max([r["id"] for r in db["reviews"]], default=0) + 1
    db["reviews"].append({
        "id": new_rid,
        "author": author,
        "location": location,
        "location_ru": location,
        "product_name": product_name,
        "product_name_ru": product_name,
        "rating": rating,
        "comment": comment,
        "comment_ru": comment,
        "approved": False,
    })
    save_db(db)
    ok_msg = (
        "Отзыв отправлен! Он появится на сайте после проверки администратором."
        if lang == "ru"
        else "Izohingiz yuborildi! Admin tasdiqlagach saytda ko‘rinadi."
    )
    return jsonify({"ok": True, "message": ok_msg})


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("admin_logged_in"):
        return redirect(url_for("admin"))

    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if username in ADMINS and ADMINS[username] == password:
            session["admin_logged_in"] = True
            session["admin_user"] = username
            return redirect(url_for("admin"))
        error = "Login yoki parol noto‘g‘ri!"
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.pop("admin_logged_in", None)
    session.pop("admin_user", None)
    return redirect(url_for("login"))


@app.route("/admin", methods=["GET", "POST"])
@admin_required
def admin():
    db = load_db()
    msg = None

    if request.method == "POST":
        action = request.form.get("action")

        if action == "save_settings":
            db["settings"]["site_title"] = request.form.get("site_title", "").strip()
            db["settings"]["site_subtitle"] = request.form.get("site_subtitle", "").strip()
            db["settings"]["site_subtitle_ru"] = request.form.get("site_subtitle_ru", "").strip()
            db["settings"]["badge1"] = request.form.get("badge1", "").strip()
            db["settings"]["badge1_ru"] = request.form.get("badge1_ru", "").strip()
            db["settings"]["badge2"] = request.form.get("badge2", "").strip()
            db["settings"]["badge2_ru"] = request.form.get("badge2_ru", "").strip()
            db["settings"]["card_number"] = request.form.get("card_number", "").strip()
            db["settings"]["card_owner"] = request.form.get("card_owner", "").strip()
            db["settings"]["tg_username"] = request.form.get("tg_username", "").strip().lstrip("@")
            db["settings"]["phone"] = request.form.get("phone", "").strip()
            db["settings"]["phone_display"] = request.form.get("phone_display", "").strip()
            save_db(db)
            msg = "Sayt sozlamalari saqlandi!"

        elif action == "add_product":
            new_id = max([p["id"] for p in db["products"]], default=0) + 1
            price = int(request.form.get("price", 0) or 0)
            discount = int(request.form.get("discount_percent", 0) or 0)
            old_price = int(request.form.get("old_price", 0) or 0)

            if discount > 0 and old_price == 0:
                old_price = price
                price = max(0, int(round(price * (100 - discount) / 100)))
            elif old_price > price and discount == 0:
                discount = int(round((old_price - price) * 100 / old_price))

            name_uz = request.form.get("name", "").strip()
            name_ru = request.form.get("name_ru", "").strip() or name_uz
            features = [x.strip() for x in request.form.get("features", "").splitlines() if x.strip()]
            features_ru = [x.strip() for x in request.form.get("features_ru", "").splitlines() if x.strip()] or list(features)
            variants = [x.strip() for x in request.form.get("variants", "").split(",") if x.strip()] or ["Standart"]
            variants_ru = [x.strip() for x in request.form.get("variants_ru", "").split(",") if x.strip()] or list(variants)
            det_title = request.form.get("details_title", "").strip()
            det_title_ru = request.form.get("details_title_ru", "").strip() or det_title
            det_body = request.form.get("details", "").strip()
            det_body_ru = request.form.get("details_ru", "").strip() or det_body

            db["products"].append({
                "id": new_id,
                "name": name_uz,
                "name_ru": name_ru,
                "price": price,
                "old_price": old_price,
                "discount_percent": discount,
                "image": request.form.get("image", "").strip(),
                "video_url": request.form.get("video_url", "").strip(),
                "features": features,
                "features_ru": features_ru,
                "details_title": det_title,
                "details_title_ru": det_title_ru,
                "details": det_body,
                "details_ru": det_body_ru,
                "variants": variants,
                "variants_ru": variants_ru,
            })
            save_db(db)
            msg = "Yangi mahsulot qo‘shildi!"

        elif action == "edit_product":
            pid = int(request.form.get("pid", 0))
            for p in db["products"]:
                if p["id"] == pid:
                    price = int(request.form.get("price", p["price"]) or 0)
                    discount = int(request.form.get("discount_percent", 0) or 0)
                    old_price = int(request.form.get("old_price", 0) or 0)

                    if discount > 0 and old_price <= price:
                        old_price = max(old_price, price)
                        price = max(0, int(round(old_price * (100 - discount) / 100)))
                    elif old_price > price and discount == 0:
                        discount = int(round((old_price - price) * 100 / old_price))

                    name_uz = request.form.get("name", p["name"]).strip()
                    name_ru = request.form.get("name_ru", "").strip() or name_uz
                    features = [x.strip() for x in request.form.get("features", "").splitlines() if x.strip()]
                    features_ru = [x.strip() for x in request.form.get("features_ru", "").splitlines() if x.strip()] or list(features)
                    variants = [x.strip() for x in request.form.get("variants", "").split(",") if x.strip()] or ["Standart"]
                    variants_ru = [x.strip() for x in request.form.get("variants_ru", "").split(",") if x.strip()] or list(variants)
                    det_title = request.form.get("details_title", "").strip()
                    det_title_ru = request.form.get("details_title_ru", "").strip() or det_title
                    det_body = request.form.get("details", "").strip()
                    det_body_ru = request.form.get("details_ru", "").strip() or det_body

                    p["name"] = name_uz
                    p["name_ru"] = name_ru
                    p["price"] = price
                    p["old_price"] = old_price
                    p["discount_percent"] = discount
                    p["image"] = request.form.get("image", p["image"]).strip()
                    p["video_url"] = request.form.get("video_url", p.get("video_url", "")).strip()
                    p["features"] = features
                    p["features_ru"] = features_ru
                    p["details_title"] = det_title
                    p["details_title_ru"] = det_title_ru
                    p["details"] = det_body
                    p["details_ru"] = det_body_ru
                    p["variants"] = variants
                    p["variants_ru"] = variants_ru
                    break
            save_db(db)
            msg = "Mahsulot yangilandi!"

        elif action == "delete_product":
            pid = int(request.form.get("pid", 0))
            db["products"] = [p for p in db["products"] if p["id"] != pid]
            save_db(db)
            msg = "Mahsulot o‘chirildi!"

        elif action == "add_review":
            new_rid = max([r["id"] for r in db["reviews"]], default=0) + 1
            rating = max(1, min(5, int(request.form.get("rating", 5) or 5)))
            loc_uz = request.form.get("location", "").strip()
            loc_ru = request.form.get("location_ru", "").strip() or loc_uz
            prod_uz = request.form.get("product_name", "").strip()
            prod_ru = request.form.get("product_name_ru", "").strip() or prod_uz
            comm_uz = request.form.get("comment", "").strip()
            comm_ru = request.form.get("comment_ru", "").strip() or comm_uz

            db["reviews"].append({
                "id": new_rid,
                "author": request.form.get("author", "").strip() or "Mijoz",
                "location": loc_uz,
                "location_ru": loc_ru,
                "product_name": prod_uz,
                "product_name_ru": prod_ru,
                "rating": rating,
                "comment": comm_uz,
                "comment_ru": comm_ru,
                "approved": True,
            })
            save_db(db)
            msg = "Mijoz fikri qo‘shildi!"

        elif action == "edit_review":
            rid = int(request.form.get("rid", 0))
            for r in db["reviews"]:
                if r["id"] == rid:
                    loc_uz = request.form.get("location", "").strip()
                    loc_ru = request.form.get("location_ru", "").strip() or loc_uz
                    prod_uz = request.form.get("product_name", "").strip()
                    prod_ru = request.form.get("product_name_ru", "").strip() or prod_uz
                    comm_uz = request.form.get("comment", "").strip()
                    comm_ru = request.form.get("comment_ru", "").strip() or comm_uz

                    r["author"] = request.form.get("author", r["author"]).strip() or "Mijoz"
                    r["location"] = loc_uz
                    r["location_ru"] = loc_ru
                    r["product_name"] = prod_uz
                    r["product_name_ru"] = prod_ru
                    r["rating"] = max(1, min(5, int(request.form.get("rating", r.get("rating", 5)) or 5)))
                    r["comment"] = comm_uz
                    r["comment_ru"] = comm_ru
                    r["approved"] = request.form.get("approved") == "on"
                    break
            save_db(db)
            msg = "Mijoz fikri yangilandi!"

        elif action == "delete_review":
            rid = int(request.form.get("rid", 0))
            db["reviews"] = [r for r in db["reviews"] if r["id"] != rid]
            save_db(db)
            msg = "Mijoz fikri o‘chirildi!"

    return render_template(
        "admin.html",
        settings=db["settings"],
        products=db["products"],
        reviews=db["reviews"],
        msg=msg,
        admin_user=session.get("admin_user", "admin"),
    )


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)