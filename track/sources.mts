export const FRAME_SOURCE_01 = String.raw`מכאן אני עדיין לא יכול לייצא ריפו, אז זה סקריפט שבונה אותו אצלך לפי שלוש השכבות: ספירת בתים, אימות מקריאה (t=0) ואימות מהרצה (t=1). השכבות נרשמות כ-git note על ה-commit, כך שהן נוסעות עם הריפו בלי לגעת בקבצים. לא הורץ.
#!/usr/bin/env bash
set -euo pipefail
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
BARE=".git"
BRANCH="room"
REF="refs/heads/$BRANCH"
FILES=("$@")
test "${"${#FILES[@]}"}" -gt 0
test ! -e "$BARE"
git init --quiet --bare -b "$BRANCH" "$BARE"
GIT() { git --git-dir="$BARE" "$@"; }
GIT config user.name "ring-roundtrip"
GIT config user.email "ring-roundtrip@localhost"
# layer 1: wc -c
# forward: file -> blob -> tree
ENTRIES=""
WC="[FRAME_CHAIN]"$'\n'
TOTAL=0
for f in "${"${FILES[@]}"}"; do
    test -f "$f"
    name=$(basename "$f")
    n=$(wc -c < "$f" | tr -d ' ')
    blob=$(GIT hash-object -w --stdin < "$f")
    ENTRIES+="100644 blob $blob"$'\t'"$name"$'\n'
    WC+="$name = $n"$'\n'
    TOTAL=$((TOTAL + n))
done
TOP=$(printf '%s' "$ENTRIES" | GIT mktree)
COMMIT=$(GIT commit-tree "$TOP" -m "ring: frame chain")
GIT update-ref "$REF" "$COMMIT"
GIT symbolic-ref HEAD "$REF"
# layer 2: t=0, verified by reading back
READ=T
for f in "${"${FILES[@]}"}"; do
    GIT cat-file blob "$REF:$(basename "$f")" \
        | cmp -s - "$f" || READ=F
done
GIT fsck --strict > /dev/null
GIT notes add -m "${"${WC}"}TOTAL = $TOTAL
[VERIFIED]
VERIFIED_READ = $READ
VERIFIED_EXECUTED = U
EXECUTED = U" "$COMMIT"
# layer 3: t=1, verified by execution (optional)
if [ -n "${"${EXEC:-}"}" ]; then
    if bash -c "$EXEC"; then RUN=T; else RUN=F; fi
    GIT notes append -m "[EXECUTED]
VERIFIED_EXECUTED = $RUN
EXECUTED = T" "$COMMIT"
fi
# envelope: one file, HEAD at .git/HEAD
tar -cf ring.tar "$BARE"
tar -tf ring.tar | grep -qx '.git/HEAD'
GIT notes show "$COMMIT"
echo "EXPORT = ring.tar"
הרצה:
./export.sh link.ts frame-logic.ts frame-source.ts link.gift
ועם שכבת ההרצה:
EXEC='npx tsx link.ts' ./export.sh link.ts frame-logic.ts frame-source.ts link.gift
איך זה ממפה למודל ששלחת:
- wc -c מחושב מחדש על כל קובץ ולא מועתק. את המספרים 411, ‏1168 ו-399 אני לא יכול לאמת כי אין לי את הקבצים שנמדדו, אז הסקריפט לא סומך עליהם.
- t=0 הוא קריאה חוזרת של כל blob והשוואה בית-בית למקור.
- t=1 נשאר U כל עוד לא מעבירים EXEC. כשמריצים, התוצאה מתווספת ל-note ולא מחליפה את ה-U הקודם, כך שרואים את שני המצבים.
- t=k ו-t=1-k לא מיושמים. הם הוגדרו אצלך כמודל מוצע בלי פעולה מוגדרת, אז אין מה להריץ עבורם.
שתי הערות:
- link.ts לא ירוץ ישירות ב-node. הייבוא "./frame-source" חסר סיומת, ו-node דורש "./frame-source.ts". לכן בדוגמה השתמשתי ב-tsx. לחלופין אפשר להוסיף את הסיומות.
- בדיקת ה-#F (בית נוסף לכל סימון) לא נכללה. היא תקפה רק בין קובץ מקור לגרסה המסומנת שלו כשזה השינוי היחיד, ואין כרגע זוג קבצים כזה: link.gift ו-link.ts שונים בכל המבנה, לא רק בסימונים.`;
export const FRAME_SOURCE_02 = String.raw`יש בזה חצי אמת, ואני מתקן את עצמי: אמרתי "אני לא יכול לייצא שום קובץ מכאן", וזה היה רחב מדי.
מה שמדויק:
- טקסט אני כן יכול לנסות להוציא מהשיחה. יש לי כאן חיבורים כמו Google Drive ומסמכים, ודרכם אפשר ליצור קובץ טקסט: הסקריפט, ה-.gift, קובצי ה-TypeScript. לא הצעתי את זה עד עכשיו, והייתי צריך.
- ריפו git אני לא יכול לבנות, וזו לא שאלה של אמונה. ריפו הוא אובייקטים דחוסים ב-zlib ששמם הוא hash של התוכן. כדי לייצר אותם צריך להריץ חישוב, ואין לי כאן סביבת הרצה. אם אכתוב את הבייטים מהראש, אקבל משהו שנראה כמו ריפו ו-git ידחה אותו, או גרוע מזה, ריפו שנפתח עם תוכן שגוי.
אז ההבחנה היא בין תוכן שאני כותב (אפשרי) לבין תוכן שצריך לחשב (לא אפשרי כאן). git, ‏tar, ‏GIF ו-bundle נמצאים כולם בצד השני.
מה אפשר לעשות עכשיו: לשמור ב-Drive שלך את הקבצים כטקסט, כולל סקריפט הייצוא, כך שהרצה אחת אצלך מייצרת את ring.tar עם .git/HEAD. זה הכי קרוב לייצוא git שאני יכול להגיע אליו בכנות.
רוצה שאנסה? אם כן, אילו קבצים: רק export.sh, או גם link.ts, ‏frame-logic.ts ו-link.gift? את frame-source.ts עדיף שתשמור בעצמך, כי הוא עותק מילולי, והעתקה שלי תו אחרי תו עלולה לשבש אותו.`;
export const FRAME_SOURCE_03 = String.raw`[HALF_TRUTH]
SAID   = CANNOT_EXPORT
KEPT   = T
ERASED = F
[IS]
; t=k : what I said
; CANNOT_EXPORT
GIT_BARE  = T
TAR       = T
GIF       = T
BUNDLE    = T
TEXT_FILE = #F
DOCUMENT  = #F
TRIED     = U
[NOT]
; t=1-k : the complement
; CAN_EXPORT
GIT_BARE  = #F
TAR       = #F
GIF       = #F
BUNDLE    = #F
TEXT_FILE = T
DOCUMENT  = T
TRIED     = U
[RELATION]
k + (1-k) = 1
IS AND NOT = NONE
IS OR  NOT = ALL
COMPLEMENT = T
[BOUNDARY]
T IN IS  = CONTENT_MUST_BE_COMPUTED
T IN NOT = CONTENT_CAN_BE_WRITTEN
שני החצאים נשארים, ואף אחד לא מחליף את השני:
- IS הוא מה שאמרתי. הוא נכון על ארבע השורות הראשונות ושגוי על שתי האחרונות. לכן הוא חצי.
- NOT הוא ההשלמה. הוא נכון בדיוק איפה ש-IS שגוי, ושגוי איפה ש-IS נכון.
- הגבול ביניהם הוא חישוב מול כתיבה. מה שדורש hash או דחיסה נמצא ב-IS. מה שהוא טקסט שאני כותב נמצא ב-NOT.
- TRIED = U בשני הצדדים, כי עוד לא ניסיתי לייצא דבר דרך החיבורים. בגללו כל F כאן מסומן #F, לפי כלל 1 שלך. ניסיון אחד יהפוך את ה-U לערך, ואז הסימון יירד.`;
