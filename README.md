# טפסי חדר הפרחים — דמו, משתלת חבצלת

שמות ומחירים בטפסים הם לדוגמה בלבד.

- בית: https://poppelor.github.io/havatzelet-zer-ishi-demo/
- זר בהתאמה אישית: https://poppelor.github.io/havatzelet-zer-ishi-demo/zer-ishi.html
- דוח זרים שהוכנו היום: https://poppelor.github.io/havatzelet-zer-ishi-demo/bouquets.html
- קבלת סחורה: https://poppelor.github.io/havatzelet-zer-ishi-demo/receiving.html
- דוח בלאי: https://poppelor.github.io/havatzelet-zer-ishi-demo/waste.html
- הזרים הנבחרים של אורלי: https://poppelor.github.io/havatzelet-zer-ishi-demo/selected-bouquets.html
- קטלוג הזרים עם תמונות: https://poppelor.github.io/havatzelet-zer-ishi-demo/bouquet-types/
- גיליון: https://docs.google.com/spreadsheets/d/1l_JPnqbnNw5dmrVyC6e7q0_EUOnVGSuPij3Ub1Qnoes/edit

## פריסת הסקריפט מחדש (חובה לטפסים החדשים)

הטופס הישן (זר בהתאמה אישית) ממשיך לעבוד בלי פריסה חדשה.
הטפסים החדשים נשמרים ללשוניות נפרדות רק אחרי עדכון הפריסה הקיימת, בלי לשנות את כתובת ה-/exec:

1. לפתוח את הגיליון.
2. תוספים > Apps Script.
3. להחליף את `Code.gs` בתוכן שב-`apps-script/Code.gs`, ולשמור.
4. פריסה > ניהול פריסות > עיפרון על הפריסה הקיימת.
5. ב"גרסה" לבחור "גרסה חדשה", ולאשר פריסה.
   להשאיר: הרצה בתור — אני; מי יש לו גישה — כל אחד.
   לא ליצור פריסה חדשה.

## הזרים הנבחרים של אורלי

הטופס `selected-bouquets.html` שולח לפריסה החיה (v1) בפורמט של הטופס הישן, ולכן הוא עובד בלי פריסה מחדש.
כל זר נכנס כשורה בלשונית "דיווחים" עם "מי מילא" = "זרים נבחרים". השם, הגודל, המחיר וההרכב נמצאים בעמודת ההערות, והצילום נשמר בדרייב.
לסנכרון לקטלוג: מורידים את הגיליון כ-xlsx ומריצים `python3 tools/sync-orly.py --xlsx <קובץ>`, ואז מבצעים commit ו-push.
