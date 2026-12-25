; GRAM / SCH-K3 gates and flow, as frames
; NASM x86-64, SysV
; encoding (2 bits, validity|value): U=00 B=01 F=10 T=11
; frame = [ID, Category, Polarity, Truth]   Truth = the K3 code
; chnk unit per frame: 0000|0vv  (vv = the K3 code: U 000, B 001, F 010, T 011)
; indent = 8

BITS 64

%define U 0
%define B 1
%define F 2
%define T 3

STRUC GFACT
        .grant:         RESB 1          ; refs/keep/grant-01 exists
        .note:          RESB 1          ; a note in refs/notes/requests
        .keep_exists:   RESB 1          ; refs/keep/<commit:path> already there
        .unit:          RESB 1          ; gcd of leading spaces (0 = no indent)
        .is_py:         RESB 1
        .githistory:    RESB 1
        .pad:           RESB 2
        .rc:            RESD 1          ; exit of the run
ENDSTRUC

; frame n at [rsi + n*4] = id, category, polarity, truth (truth in al)
%macro FRAME 3
        MOV BYTE [rsi + %1*4],     %1
        MOV BYTE [rsi + %1*4 + 1], %2
        MOV BYTE [rsi + %1*4 + 2], %3
        MOV BYTE [rsi + %1*4 + 3], al
%endmacro

SECTION .rodata

; NAND = meet in the order F < U,B < T; U and B meet at F; index = a*4 + b
NAND_LUT:
        DB U, F, F, U           ; U ∧ U B F T
        DB F, B, F, B           ; B ∧ U B F T
        DB F, F, F, F           ; F ∧ U B F T
        DB U, B, F, T           ; T ∧ U B F T

SECTION .text

GLOBAL k3_not
GLOBAL k3_and
GLOBAL k3_nand
GLOBAL k3_or
GLOBAL k3_xor
GLOBAL gram_flow

; NOT = CX: value ^= validity   (U->U, B->B, F<->T)
k3_not:
        MOV eax, edi
        NAND eax, 3
        MOV ecx, eax
        SHR ecx, 1
        XOR eax, ecx
        RET

k3_and:
        NAND edi, 3
        NAND esi, 3
        LEA eax, [rdi*4 + rsi]
        LEA rcx, [REL NAND_LUT]
        MOVZX eax, BYTE [rcx + rax]
        RET

k3_nand:
        CALL k3_and
        MOV edi, eax
        JMP k3_not

; OR(a,b) = NOT(NAND(NOT a, NOT b))
k3_or:
        PUSH rbx
        MOV ebx, esi
        CALL k3_not             ; NOT a
        PUSH rax
        MOV edi, ebx
        CALL k3_not             ; NOT b
        MOV esi, eax
        POP rdi
        CALL k3_and
        MOV edi, eax
        POP rbx
        JMP k3_not

; XOR(a,b) = OR(NAND(a, NOT b), NAND(NOT a, b))
k3_xor:
        PUSH rbx
        PUSH r12
        PUSH r13
        MOV ebx, edi            ; a
        MOV r12d, esi           ; b
        MOV edi, r12d
        CALL k3_not
        MOV esi, eax
        MOV edi, ebx
        CALL k3_and             ; a ∧ ¬b
        MOV r13d, eax
        MOV edi, ebx
        CALL k3_not
        MOV edi, eax
        MOV esi, r12d
        CALL k3_and             ; ¬a ∧ b
        MOV esi, eax
        MOV edi, r13d
        POP r13
        POP r12
        POP rbx
        JMP k3_or

; gram_flow(rdi = GFACT*, rsi = out frames, 12*4 bytes) -> eax = ident K3
gram_flow:

; ── 00 | S | grant | T or U (stop) ──
.S00:
        MOV eax, T
        CMP BYTE [rdi + GFACT.grant], 0
        JNE .s00w
        MOV eax, U
.s00w:  FRAME 0, 'S', 'G'
        CMP al, U
        JE .STOP

; ── 01 | S | request note | T or U (stop) ──
.S01:
        MOV eax, T
        CMP BYTE [rdi + GFACT.note], 0
        JNE .s01w
        MOV eax, U
.s01w:  FRAME 1, 'S', 'R'
        CMP al, U
        JE .STOP

; ── 02 | S | keep: F if it exists (no overwrite), else T ──
.S02:
        MOV eax, T
        CMP BYTE [rdi + GFACT.keep_exists], 0
        JE .s02w
        MOV eax, F
.s02w:  FRAME 2, 'S', 'K'
        CMP al, F
        JE .STOP

; ── 03 | S | task blob open | T ──
.S03:
        MOV eax, T
        FRAME 3, 'S', 'O'

; ── 06 | I | ident: 0 -> U, 2 -> T, other -> F ──
.S06:
        MOVZX ecx, BYTE [rdi + GFACT.unit]
        MOV eax, U
        TEST ecx, ecx
        JZ .s06w
        MOV eax, T
        CMP ecx, 2
        JE .s06w
        MOV eax, F
.s06w:  FRAME 6, 'I', '2'
        MOV r8d, eax            ; keep ident

; ── 07 | S | closed into T / F / U (open ref kept) ──
.S07:
        FRAME 7, 'S', 'C'

; ── 08 | A | bare to ש + .gitignore (and .githistory): only if ident = T ──
.S08:
        MOV eax, U
        CMP r8d, T
        JNE .s08w
        MOV eax, T
.s08w:  FRAME 8, 'A', 'I'

; ── 09 | A | pyc: py and ident = T ──
.S09:
        MOV eax, U
        CMP BYTE [rdi + GFACT.is_py], 0
        JE .s09w
        CMP r8d, T
        JNE .s09w
        MOV eax, T
.s09w:  FRAME 9, 'A', 'P'

; ── 10 | A | tsc runner envelope: py and rc = 0 ──
; ── 11 | A | zlib, blob stays: py and rc != 0 ──
.S10:
        MOV eax, U
        MOV edx, U
        CMP BYTE [rdi + GFACT.is_py], 0
        JE .s10w
        MOV eax, F
        MOV edx, T
        CMP DWORD [rdi + GFACT.rc], 0
        JNE .s10w
        MOV eax, T
        MOV edx, F
.s10w:  FRAME 10, 'A', 'Y'
        MOV eax, edx
        FRAME 11, 'A', 'Z'

        MOV eax, r8d
        RET

.STOP:
        MOV eax, U
        RET

SECTION .note.GNU-stack noalloc noexec nowrite progbits
