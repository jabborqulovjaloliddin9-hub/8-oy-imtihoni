# Kirim-Chiqim Shaxsiy Moliya Nazorati API

Ushbu loyiha shaxsiy moliya (kirim va chiqimlar)ni nazorat qilish va boshqarish imkonini beruvchi, Django REST Framework (DRF) da qurilgan premium darajadagi backend tizimidir. Tizim foydalanuvchilarga o'zlarining hisob raqamlarini (karta, naqd pul va valyuta), toifalarini (kategoriyalar) boshqarish va turli davrlar kesimida (kunlik, haftalik, oylik, custom) vizual hisobotlarni olish imkonini beradi.

## 🌟 Asosiy Imkoniyatlar va Xususiyatlar

1. **JWT Autentifikatsiya (SimpleJWT)**:
   - Ro'yxatdan o'tish (`SignUp`) va Tizimga kirish (`Login`).
   - Ro'yxatdan o'tgandan so'ng darhol tizimga kirish tokenlari beriladi (Premium UX).
2. **Avtomatik Balans Boshqaruvi**:
   - Kirim yoki Chiqim tranzaksiyasi yaratilganda, o'zgartirilganda yoki o'chirilganda, tegishli hisob (`Account`) balansi **avtomatik va xavfsiz (atomic tranzaksiyada)** qayta hisoblanadi.
3. **Standart Toifalar (Data Migrations)**:
   - Loyiha ishga tushishi bilan ma'lumotlar bazasida standart toifalar ("Oylik", "Avans", "Yo'lkira", "Tushlik", "Salomatlik" va hokazo) avtomatik ravishda tayyor bo'ladi.
4. **Kengaytirilgan Hisobotlar (Reports API)**:
   - Kunlik, haftalik, oylik va erkin vaqt oralig'i (custom) uchun umumiy kirim, chiqim, sof foyda va toifalar kesimidagi ulushlarni (summa va foiz ko'rinishida) guruhlab beradi.
5. **Swagger va ReDoc interaktiv hujjatlari**:
   - Barcha API so'rovlarni interaktiv tarzda tekshirish imkoniyati.
6. **Postman Kolleksiyasi**:
   - Loyiha ildizida barcha so'rovlar yozilgan Postman fayli mavjud.
7. **Avtomatlashtirilgan Unit Testlar**:
   - 8 ta to'liq qamrovli test ssenariylari mavhud.

---

## 🛠️ Texnologiyalar

- **Dasturlash tili**: Python 3.12+
- **Freymvork**: Django 5.x / 6.x & Django REST Framework (DRF)
- **Token Autentifikatsiya**: `djangorestframework-simplejwt`
- **API Hujjatlar**: `drf-yasg` (Swagger & ReDoc)
- **Filtrlash**: `django-filter`
- **Ma'lumotlar bazasi**: SQLite (Tizimni tezda ishga tushirish uchun qulay)

---

## 🚀 Loyihani Ishga Tushirish Yo'riqnomasi

### 1. Loyihani yuklab oling va virtual muhitni ishga tushiring:
```bash
# Virtual muhitni yaratish
python -m venv .venv

# Windows tizimida ishga tushirish
.venv\Scripts\activate

# Linux/macOS tizimida ishga tushirish
source .venv/bin/activate
```

### 2. Kutubxonalarni o'rnating:
```bash
pip install -r requirements.txt
# Yoki qo'lda o'rnatish
pip install django djangorestframework djangorestframework-simplejwt drf-yasg django-filter django-cors-headers
```

### 3. Migratsiyalarni amalga oshiring va standart toifalarni yuklang:
```bash
python manage.py migrate
```
*(Ushbu buyruq bazani yaratadi va standart toifalarni avtomatik tarzda to'ldiradi).*

### 4. Admin (Superuser) yaratish:
```bash
python manage.py createsuperuser
```

### 5. Serverni ishga tushiring:
```bash
python manage.py runserver
```
Server standart holatda `http://127.0.0.1:8000/` manzilida ishga tushadi.

---

## 🧪 Avtomatlashtirilgan Testlarni Ishga Tushirish

Barcha yozilgan unit testlarni tekshirish uchun quyidagi buyruqni bajaring:
```bash
python manage.py test
```

---

## 📖 API Hujjatlari va Qo'llanma

Loyihani ishga tushirgandan so'ng brauzeringiz orqali quyidagi manzillarga kiring:
- **Swagger UI**: [http://127.0.0.1:8000/api/v1/swagger/](http://127.0.0.1:8000/api/v1/swagger/)
- **ReDoc UI**: [http://127.0.0.1:8000/api/v1/redoc/](http://127.0.0.1:8000/api/v1/redoc/)
- **Admin Panel**: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

### Muhim API Endpoinlari:

#### 1. Autentifikatsiya (Avtorizatsiyasiz kirish)
- `POST /api/v1/auth/signup/` - Ro'yxatdan o'tish (username, email va password bilan)
- `POST /api/v1/auth/login/` - Login (Access va Refresh token beradi)
- `POST /api/v1/auth/token/refresh/` - Tokenni yangilash

#### 2. Hisoblar (Accounts)
- `GET /api/v1/accounts/` - Foydalanuvchining barcha hisoblari (karta, naqd, va hk.)
- `POST /api/v1/accounts/` - Yangi hisob yaratish (masalan: `balance=500000`, `currency="UZS"`)
- `GET/PUT/PATCH/DELETE /api/v1/accounts/<id>/` - Tanlangan hisobni boshqarish

#### 3. Kategoriyalar (Categories)
- `GET /api/v1/categories/` - Barcha tizim va foydalanuvchining o'z toifalari ro'yxati
- `POST /api/v1/categories/` - Yangi shaxsiy toifa yaratish

#### 4. Tranzaksiyalar (Incomes & Expenses)
- `GET /api/v1/transactions/` - Barcha kirim va chiqimlar ro'yxati
- `GET /api/v1/incomes/` - Faqat kirim tranzaksiyalari
- `POST /api/v1/incomes/` - Yangi kirim yaratish (hisob balansi avtomatik oshadi)
- `GET /api/v1/expenses/` - Faqat chiqim tranzaksiyalari
- `POST /api/v1/expenses/` - Yangi chiqim yaratish (hisob balansi avtomatik kamayadi)
- `DELETE /api/v1/transactions/<id>/` - Tranzaksiyani o'chirish (balans qayta tiklanadi)

#### 5. Hisobotlar (Reports Summary)
- `GET /api/v1/reports/summary/` - Davrlar bo'yicha moliyaviy hisobot
  - Parametrlar: `period` (`day`, `week`, `month`, `custom`)
  - Agar `period=custom` bo'lsa, qo'shimcha ravishda `start_date=YYYY-MM-DD` va `end_date=YYYY-MM-DD` yuboriladi.
  - Javobda umumiy kirim, umumiy chiqim, sof foyda va toifalar kesimida foiz hisoblab beriladi.

---

## 📮 Postman Orqali Test Qilish va API Hujjatlari

Loyihani osonroq test qilish uchun loyihaning asosiy papkasida joylashgan `Kirim_Chiqim_API.postman_collection.json` faylini Postman dasturiga **Import** qiling. Unda barcha so'rovlar va atrof-muhit o'zgaruvchilari tayyor holatda sozlangan.

### ⚙️ Environment Variables (Muhit O'zgaruvchilari)
Kolleksiya quyidagi o'zgaruvchilarni avtomatik tarzda sozlaydi:
* `base_url`: `http://127.0.0.1:8000` (Loyiha manzili)
* `token`: JWT Access Token (Login qilganda avtomatik o'rnatiladi)
* `refresh`: JWT Refresh Token (Login qilganda avtomatik o'rnatiladi)

---

### 📂 API So'rovlari Strukturasi va Namunalari

#### 1. Autentifikatsiya (Authentication)
* **Ro'yxatdan o'tish (SignUp):** `POST {{base_url}}/api/v1/auth/signup/`
  * Body (JSON):
    ```json
    {
        "username": "jaloliddin",
        "email": "jaloliddin@gmail.com",
        "password": "parol12345"
    }
    ```
* **Tizimga kirish (Login JWT):** `POST {{base_url}}/api/v1/auth/login/`
  * Body (JSON):
    ```json
    {
        "username": "jaloliddin",
        "password": "parol12345"
    }
    ```
  * *Eslatma:* Login so'rovi muvaffaqiyatli yakunlangach, uning `Tests` skripti avtomatik ravishda yangi tokenlarni Postman-ga saqlab qo'yadi.

#### 2. Hisoblar (Accounts)
* **Hisob yaratish:** `POST {{base_url}}/api/v1/accounts/`
  * Headers: `Authorization: Bearer {{token}}`
  * Body (JSON):
    ```json
    {
        "name": "Uzcard Karta",
        "balance": 200000.00,
        "currency": "UZS",
        "account_type": "CARD"
    }
    ```

#### 3. Toifalar (Categories)
* **Toifa yaratish:** `POST {{base_url}}/api/v1/categories/`
  * Headers: `Authorization: Bearer {{token}}`
  * Body (JSON):
    ```json
    {
        "name": "Tushlik / Ovqatlanish",
        "type": "EXPENSE",
        "icon": "🍔"
    }
    ```

#### 4. Tranzaksiyalar (Ko'p valyutali tizim)
Endilikda siz tranzaksiyalarni boshqa xorijiy valyutalarda kiritishingiz mumkin, tizim ularni real vaqt rejimida O'zbekiston Respublikasi Markaziy Banki (CBU) kursi bo'yicha so'mga (`UZS`) o'girib saqlaydi va hamyon balansini yangilaydi.

* **Kirim yaratish (USD):** `POST {{base_url}}/api/v1/incomes/`
  * Headers: `Authorization: Bearer {{token}}`
  * Body (JSON):
    ```json
    {
        "original_amount": 100000.00,
        "original_currency": "USD",
        "account": 2,
        "category": 1,
        "description": "Dollarda olingan frilans puli"
    }
    ```
* **Chiqim yaratish (EUR):** `POST {{base_url}}/api/v1/expenses/`
  * Headers: `Authorization: Bearer {{token}}`
  * Body (JSON):
    ```json
    {
        "original_amount": 20000.00,
        "original_currency": "EUR",
        "account": 2,
        "category": 2,
        "description": "Yevroda chet el xizmati uchun to'lov"
    }
    ```

#### 5. Hisobotlar (Reports & Statistics)
* **Hisobot olish:** `GET {{base_url}}/api/v1/reports/summary/?period=month`
  * Headers: `Authorization: Bearer {{token}}`
  * **Response tarkibi:**
    * `summary`: So'mdagi umumiy kirim, chiqim va joriy balans.
    * `currency_summary`: USD, EUR, RUB, UZS valyutalari kesimida alohida aylanma summalari va sof balans.
    * `category_currency_breakdown`: Har bir kategoriya bo'yicha qaysi valyutalarda kirim va chiqim qilinganining batafsil taqsimoti.

