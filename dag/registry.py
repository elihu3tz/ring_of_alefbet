"""dag/registry.py -- the translated registry of frame kinds: 64 six-bit ids, each with its English frame name
and its Hebrew word, as given by the user ("הוסף לתקשורת"). Writes registry.cells beside itself.

In the communication a frame kind is its id:
    6 bits  00..3F                       (fits beside ל's lines: one byte, the two high bits 00)
    in a CHNK line by name or id         CHNK|<from>|<to>|<FRAME>|...   or   ...|<id hex>|...
    in gematria (stats/gematria_gif.py)  the id byte as one numeral, e.g. 22 FRAME = ל״ד
The table is kept as the user gave it; nothing is renamed or reinterpreted here.

Run:  python dag/registry.py
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'stats'))
import gematria_gif as G

REGISTRY = """
00 RAW גולמי|01 BYTE בית|02 BLOB אובייקט תוכן|03 TREE עץ|04 COMMIT רשומת גרסה|05 TAG תגית|06 REF הפניה|07 HEAD מצביע נוכחי
08 NOTE הערה|09 INDEX אינדקס|0A WORKTREE עץ עבודה|0B BARE מאגר חשוף|0C CONFIG תצורה|0D REFLOG יומן הפניות|0E STASH אחסון זמני|0F PACK חבילה
10 HASH גיבוב|11 SIGNATURE חתימה|12 PARENT אב|13 ANCESTOR אב קדמון|14 SNAPSHOT תמונת מצב|15 DELTA שינוי|16 DIFF הפרש|17 PATCH תיקון
18 MERGE מיזוג|19 REBASE שינוי בסיס|1A FORWARD קדימה|1B BACKWARD לאחור|1C RETURN החזרה|1D ROUNDTRIP הלוך ושוב|1E VERIFY אימות|1F FSCK בדיקת תקינות
20 REG אוגר|21 CTX_REG אוגר הקשר|22 FRAME פריים|23 REFRAME מסגור מחדש|24 ELEMENT אלמנט|25 NESTING קינון|26 HIGHLIGHT הדגשה תחבירית|27 COLOR צבע
28 TRUE אמת|29 NOT_TRUE אימות ניחוש|2A PRODUCT מכפלה|2B QUOTIENT מנה|2C WEIGHT משקל|2D DERIVATIVE נגזרת|2E NOT_DERIVATIVE נגזרת משלימה|2F NULL ערך חסר
30 CLONE שכפול|31 FETCH משיכה ללא שילוב|32 PUSH דחיפה|33 PULL משיכה ושילוב|34 BUNDLE צרור|35 ARCHIVE ארכיון|36 TAR מעטפת ארכיון|37 ZIP מעטפת דחוסה
38 GIF מעטפת תמונה|39 GIFT תבנית שאלות|3A EXPORT ייצוא|3B IMPORT ייבוא|3C RECORDED נרשם|3D EXECUTED הורץ|3E RESERVED שמור|3F RESERVED שמור
"""
ROWS = [tuple(e.split(' ', 2)) for line in REGISTRY.strip().splitlines() for e in line.split('|')]
BY_ID = {int(i, 16): (name, heb) for i, name, heb in ROWS}
BY_NAME = {name: int(i, 16) for i, name, heb in ROWS if name != 'RESERVED'}


def check():
    assert [int(i, 16) for i, _, _ in ROWS] == list(range(64)), 'ids are not 00..3F in order'
    assigned = [r for r in ROWS if r[1] != 'RESERVED']
    assert len(ROWS) == 64 and len(assigned) == 62 and len(BY_NAME) == 62, 'capacity'
    assert len({h for _, _, h in assigned}) == 62, 'a Hebrew word is used twice'
    return len(ROWS), len(assigned), 64 - len(assigned)


def main():
    total, assigned, reserved = check()
    cells = ['# registry: the translated registry of frame kinds, as the user gave it; id = 6 bits; kept, not reinterpreted',
             f'one registry=total {total}|assigned {assigned}|reserved {reserved}|ids 00..3F in order|names unique|Hebrew words unique']
    for i, name, heb in ROWS:
        n = int(i, 16)
        cells.append(f'frame {i}={name}|{heb}|bits {n:06b}|gematria {G.numeral(n)}')
    cells.append('held use=CHNK|<from>|<to>|<FRAME or id>|...|the id is one byte with the two high bits 00|in gematria the id is one numeral')
    with open(os.path.join(HERE, 'registry.cells'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(cells) + '\n')
    print('\n'.join(cells[:4] + ['...'] + cells[-3:]))


if __name__ == '__main__':
    main()
