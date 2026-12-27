# 403 → 200 ב־mos.fet, namespace @elihu3tz
קלט: source.cells, שלוש שורות UTF-8 מתוך 403.dag.cells: `node 263=`, `edge200 263→200.1=`, `node200 200.1=`.
פלט:
- 403.mos, 200.mos: מעטפת MOS1 עם member אחד בכל אחת.
- mos.fet.mos: ‏3 שורות, blob של 403.mos, המילה fet, blob של 200.mos.
- 403-200.mos.fet: ‏MOS1 עם 403.cells | fet.cells | 200.cells, בסדר הזה.
- forward: 403 mos fet mos 200. reverse: 200 mos fet mos 403.
בדיקה: `python3 connect.py check source.cells`, md5 ו־sha2 לכל member בשני הכיוונים, exit=0 כשהכול == ו־125 אחרת.
ל־fet.mos בצד השני: החיבור בין השניים הוא קריאה שלנו, וההתאמה היא לפי הסדר ב־reverse.
