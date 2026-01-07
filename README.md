# Amazon E2E Automation

פרויקט בדיקות אוטומטיות עם Playwright + Python באתר Amazon.
מבוסס על **Page Object Model (POM)** ו-**Data-Driven Testing**.

---

## ארכיטקטורה

### Page Object Model (POM)
```
AmazonE2EFlow (מנהל ראשי)
├── authenticate() - התחברות או Guest mode
├── search_items_by_name_under_price() - חיפוש מוצרים תחת תקציב
├── add_items_to_cart() - הוספה לסל עם ווריאנטים
├── validate_cart_and_checkout() - אימות תוכן סל
└── assert_cart_total_not_exceeds() - אימות תקציב

Page Objects:
├── AmazonHomePage - עמוד בית וחיפוש
├── AmazonLoginPage - התחברות
├── AmazonSearchResultsPage - תוצאות חיפוש + Pagination
├── AmazonProductPage - עמוד מוצר + ווריאנטים
└── AmazonCartPage - סל קניות
```

### עקרונות
- **SRP**: כל מחלקה אחראית על תחום אחד
- **POM**: הפרדה בין UI, לוגיקה ונתונים
- **Data-Driven**: נתונים חיצוניים ב-YAML/JSON/CSV

---

## הוראות הרצה

### התקנה
```bash
pip install -r requirements.txt
playwright install chromium
```

### הרצה
```bash
# הרצה רגילה
pytest tests/test_amazon_e2e.py -v

# עם Allure דוח
pytest tests/test_amazon_e2e.py --alluredir=allure-results
allure serve allure-results

# סקריפט מוכן
./run_tests.sh
```

---

## מבנה הפרויקט

```
├── pages/                    # Page Objects
│   ├── base_page.py         # מחלקת בסיס
│   ├── amazon_*_page.py     # דפי Amazon
│   └── amazon_e2e_flow.py   # מנהל E2E
├── tests/                    # בדיקות
│   └── test_amazon_e2e.py
├── utils/                    # עזרים
│   ├── config.py            # הגדרות + ENV
│   └── helpers.py           # פונקציות עזר
├── test_data/                # נתוני טסט
│   └── search_data.yaml
├── screenshots/              # צילומי מסך
├── allure-results/          # דוחות
└── .env                     # הגדרות סביבה
```

---

## הנחות עבודה

### 🔐 Authentication
**ברירת מחדל: Guest Mode**
- הפרויקט עובד **ללא התחברות**
- הסל נשמר ב-session cookies
- ניתן להוסיף פריטים ללא חשבון

אפשרות להתחברות:
```python
flow.authenticate(email="user@example.com", password="pass", use_guest=False)
```

### 💰 מטבעות
**ברירת מחדל: USD ($)**

תמיכה ב:
- USD ($) - דולר אמריקאי
- ILS (₪) - שקל ישראלי  
- GBP (£) - פאונד
- EUR (€) - יורו

הקוד מזהה ומפרסר אוטומטית.

### 🌍 אזורים
ניתן להחליף אזור ב-`.env`:
```bash
AMAZON_BASE_URL=https://www.amazon.com    # ארה"ב (ברירת מחדל)
AMAZON_BASE_URL=https://www.amazon.co.uk  # בריטניה
AMAZON_BASE_URL=https://www.amazon.co.il  # ישראל
```

### 📦 ווריאנטים
הקוד בוחר **אקראית** מידה, צבע, כמות מהאופציות הזמינות.

---

## טכנולוגיות

- Python 3.10+
- Playwright 1.40.0
- Pytest 7.4.3
- Allure 2.13.2
- YAML/JSON/CSV לנתונים

---


