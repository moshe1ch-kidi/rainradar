# מכ"ם גשם – השירות המטאורולוגי על מפה

מפה אינטראקטיבית של מכ"ם הגשם של השירות המטאורולוגי הישראלי, שמתעדכנת אוטומטית דרך GitHub Actions ומתפרסמת ב-GitHub Pages.

## איך זה עובד

1. **GitHub Actions** רץ כל 10 דקות (`.github/workflows/radar.yml`).
2. הסקריפט `scripts/fetch_radar.py` מושך את רשימת הפריימים מ-`https://ims.gov.il/he/radar_satellite` ומוריד את התמונות (`IMSRadar4GIS_YYYYMMDDHHMM_0.png`).
3. התמונות, `frames.json` ו-`web/index.html` מתפרסמים יחד ב-GitHub Pages. הדף והתמונות יושבים באותו אתר, ולכן אין חסימה.
4. הדף (Leaflet) מניח את התמונות על המפה לפי הגבולות 29.447–34.532 צפון ו-31.766–37.865 מזרח (מתוך [geshem.space](https://github.com/yuvadm/geshem.space)).

התמונות **לא נשמרות בהיסטוריה של הריפו**. כל הרצה מעלה גרסה חדשה של האתר, כך שהריפו נשאר קטן.

## הפעלה (פעם אחת)

1. מעלים את הקבצים לריפו ב-GitHub.
2. **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. **Actions → Update rain radar → Run workflow** כדי להריץ בפעם הראשונה.
4. המפה תהיה זמינה בכתובת `https://<user>.github.io/<repo>/`.

## בדיקה מקומית

```bash
python scripts/fetch_radar.py _site
python -m http.server -d _site 8000
# http://localhost:8000
```

## הערות

- הנתונים באדיבות [השירות המטאורולוגי הישראלי](https://ims.gov.il). כתובת רשימת הפריימים לא מתועדת רשמית ועלולה להשתנות.
- בריפו ציבורי, GitHub משבית הרצות מתוזמנות אחרי 60 יום בלי פעילות בריפו. כדי להחזיר אותן לוחצים Enable ב-Actions.
