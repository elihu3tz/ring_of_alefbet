# ROA — מעגל FIX

המימוש משתמש ב־Git bare repository מקומי. התעודה היא JSON עם מזהה commit, נתיב מדויק, מזהה blob ו־SHA-256 של תוכנו. ה־Git note נשמר תחת `refs/notes/roa-fix`, בנפרד מההערות ההיסטוריות.

```mermaid
flowchart TD
    H["Git Bare Repository"]
    H --> C["Commit"]
    H --> N["Git Note"]
    N --> C
    N --> B["Blob"]
    B --> P["Git Pack"]
    C --> A{"Commit exists?"}
    B --> D{"Blob exists?"}
    N --> E{"Link valid?"}
    P --> E
    A --> G{{AND}}
    D --> G
    E --> G
    G -->|TRUE| T["FIX · Closed"]
    G -->|FALSE or U| F["fix · Open"]
    T -->|Reference| H
    F -->|Recheck| H
```

- `verify` קורא בלבד. הוא בודק שה־commit קיים, הנתיב מצביע ל־blob המדויק, ההערה מקשרת את הנתיב ואת גיבוב התוכן, ו־Git מאמת pack המכיל את ה־blob.
- `link-local` יוצר הערה ו־pack **מקומיים בלבד**, בהפעלה מפורשת. הוא אינו דורס הערה שונה, אינו מוחק אובייקטים ואינו מבצע push. הוא דורש זהות Git מקומית מוגדרת.
- T הוא סגירה; F או U משאירים את המעגל פתוח. U משמר חוסר ודאות. אין ריצה אוטומטית בלולאה. הקוד מחזיר 0 עבור T, 1 עבור F, ו־2 עבור U.
- אינדקס `results/PUBLICATIONS-ROA.json` מקשר לשני מניפסטי הפרסום, עם מזהי blob וגיבובי SHA-256. סגירת הקישור אינה הוכחה מתמטית ואינה חתימה דיגיטלית.

## הפעלה ב־Windows

בתוך תיקייה המכילה את הסקריפט, עם Python 3 ו־Git מותקנים:

```powershell
$repo = "$env:USERPROFILE\Downloads\ring.git"
$commit = git --git-dir $repo rev-parse refs/heads/publications/roa-45933899016-45934284029
python .\roa_fix.py verify --bare $repo --commit $commit --path results/PUBLICATIONS-ROA.json --blob 58630624f6d124cbabab8b04e87a0b5447907bd9
```

אם האובייקטים קיימים וההערה עדיין לא נוצרה, אפשר לאחר בדיקה להפעיל את אותה פקודה עם `link-local` במקום `verify`. היא תוסיף את ההערה המקומית ואת ה־pack אם נדרש, ולאחר מכן תבדוק את המעגל. יש להצביע על מאגר bare שבאמת מכיל את ענף הפרסומים.

## בדיקות

```
python -m unittest discover -s . -v
```

7 תרחישים עברו במאגר bare סינתטי. אימות pack במאגר GitHub המרוחק עצמו אינו זמין דרך GitHub REST.
