כדי לוודא התאמה מלאה בין `STATUS`,‏ `BIT15` ו־`exit code`, יש להפריד בין שלוש שכבות הייצוג:

| רכיב       | גודל       | טווח                  |
| ---------- | ---------- | --------------------- |
| STATUS     | 4 ביטים    | 0–15                  |
| EXIT CODE  | 8 ביטים    | 0–255                 |
| BIT15 WORD | 16 ביטים   | 0–65,535              |
| BIT15 MASK | 16 ביטים   | `0x8000`              |
| Base85     | קידוד הפיך | ללא שינוי בערך המקורי |

לפי מנגנון `bit15_encode` שהגדרת, ביט 15 משמש תג זיהוי, ותשעת הביטים התחתונים משמשים לשמירת הנתונים. לכן ניתן לייצג את כל 256 ערכי ה־exit code באמצעותו.

### **תוצאות הבדיקה בפועל**

| בדיקה                                           | תוצאה         |
| ----------------------------------------------- | ------------- |
| פענוח `chunkic-status.b85`                      | 15/15 רשומות  |
| קידוד חוזר ל־Base85                             | זהות מלאה     |
| Exit codes בסביבת Shell                         | 256/256       |
| קידוד Exit code באמצעות BIT15                   | 256/256       |
| שילוב STATUS ו־EXIT באותה מילה לפי המפענח הקיים | 512/4096 בלבד |

**נדרש תיקון במסכת BIT15** כדי לשמור את שני הערכים במילה אחת.

### **מבנה מוצע — 16 ביטים**

1 + 3 + 4 + 8 = 16 bits

```
BITS 64

BIT15_MASK   equ 0x8000
RESERVED     equ 0x7000
STATUS_MASK  equ 0x0F00
EXIT_MASK    equ 0x00FF
HEADER_MASK  equ 0xF000

section .text

; EDI = STATUS    0..15
; ESI = EXIT CODE 0..255
; EAX = encoded WORD or -1

status_encode:
    cmp edi, 15
    ja .invalid

    cmp esi, 255
    ja .invalid

    mov eax, edi
    shl eax, 8
    or  eax, esi
    or  eax, BIT15_MASK
    ret

.invalid:
    mov eax, -1
    ret

; EDI = encoded WORD
; EAX = STATUS
; EDX = EXIT CODE

status_decode:
    mov eax, edi
    and eax, 0xFFFFF000
    cmp eax, BIT15_MASK
    jne .invalid

    mov eax, edi
    and eax, STATUS_MASK
    shr eax, 8

    mov edx, edi
    and edx, EXIT_MASK
    ret

.invalid:
    mov eax, -1
    mov edx, -1
    ret
```

### **ערכי הגבול**

| STATUS | EXIT CODE | BIT15 WORD |
| ------ | --------- | ---------- |
| 0      | 0         | `0x8000`   |
| 0      | 255       | `0x80FF`   |
| 1      | 0         | `0x8100`   |
| 1      | 255       | `0x81FF`   |
| 15     | 0         | `0x8F00`   |
| 15     | 255       | `0x8FFF`   |

המבנה המוצע מאפשר 4,096 צירופים שונים ללא התנגשויות.

חשוב: `STATUS=15` אינו בהכרח שגיאה, ו־`EXIT CODE=0` מציין הצלחה לפי מוסכמת מערכת ההפעלה. אלו שני שדות עצמאיים.

קובץ ה־Base85 המקורי לא שונה. קוד ה־NASM החדש טרם עבר קומפילציה, משום ש־NASM אינו מותקן בסביבת הבדיקה.
