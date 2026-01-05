# אוטומציה לאמזון

פרויקט בדיקות אוטומטיות עם Playwright + Python.

## הרצה

```bash
pip install -r requirements.txt
playwright install chromium
pytest tests/test_amazon_e2e.py -v
```

או עם דוח:
```bash
./run_tests.sh
```

## מבנה

- pages/ - אובייקטי דפים
- tests/ - קבצי בדיקה
- test_data/ - נתונים מקובץ YAML
- screenshots/ - צילומי מסך

## בדיקות

הפרויקט בודק:
1. חיפוש מוצרים לפי מחיר מקסימלי
2. הוספה לעגלה
3. וידוא תוכן העגלה

## הגדרות

- דפדפן: Chromium
- זמן המתנה: 30 שניות
- מיון: מחיר נמוך לגבוה
- צילום מסך אוטומטי בכשלון

## טכנולוגיות

Python 3.10 | Playwright 0.4.3 | Pytest 7.4.3 | Allure 2.13.2
