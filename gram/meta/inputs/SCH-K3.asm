; ==============================================================
; SCH-K3 — FIVE LOGIC CIRCUITS
; FORMAT : NASM / x86_64
; ARCH   : UINT8
;
; IDENT 2 : AND / XOR
; IDENT 4 : NAND
; IDENT 8 : NAND(NAND) / NAND(XOR)
; ==============================================================
BITS 64
DEFAULT REL
GLOBAL _start
GLOBAL SCH_RUN
GLOBAL AND_SUM
%define U       0b00
%define F       0b01
%define T       0b10
%define IDENT2  2
%define IDENT4  4
%define IDENT8  8
%define STAGES  5
%define WIDTH   7
SECTION .rodata
; ==============================================================
; 01. K3 INPUT REGISTERS
;
;          r, f
; ==============================================================
STAGE_INPUT:
        db T, T         ; BASH
        db T, T         ; PYTHON
        db T, T         ; GREP
        db T, T         ; GIT_ADD
        db F, U         ; GIT_COMMIT
; ==============================================================
; 02. STRONG KLEENE TRUTH TABLES
;
; INDEX = (r * 3) + f
; ORDER = U, F, T
; ==============================================================
AND_TABLE:
        db U, F, U
        db F, F, F
        db U, F, T
XOR_TABLE:
        db U, U, U
        db U, F, T
        db U, T, F
OR_TABLE:
        db U, U, T
        db U, F, T
        db T, T, T
NOT_TABLE:
        db U
        db T
        db F
; ==============================================================
; 03. OUTPUT REGISTERS
;
; OFFSET 0 = AND
; OFFSET 1 = XOR
; OFFSET 2 = NAND
; OFFSET 3 = NAND(NAND)
; OFFSET 4 = NAND(XOR)
; OFFSET 5 = OR(NAND, NAND(XOR))
; OFFSET 6 = ALTERNATIVE_CONSENSUS
; ==============================================================
SECTION .bss
SCH_RUN:
        resb STAGES * WIDTH
AND_SUM:
        resb 1
SECTION .text
; ==============================================================
; 04. GATE AND — IDENT=2
;
; IN  : AL=r, DL=f
; OUT : AL=a
; ==============================================================
KAND:
        movzx eax, al
        movzx edx, dl
        lea eax, [eax + eax * 2]
        add eax, edx
        lea r8, [AND_TABLE]
        mov al, [r8 + rax]
        ret
; ==============================================================
; 05. GATE XOR — IDENT=2
; ==============================================================
KXOR:
        movzx eax, al
        movzx edx, dl
        lea eax, [eax + eax * 2]
        add eax, edx
        lea r8, [XOR_TABLE]
        mov al, [r8 + rax]
        ret
; ==============================================================
; 06. GATE NOT
;
; NOT(T) = F
; NOT(F) = T
; NOT(U) = U
; ==============================================================
KNOT:
        movzx eax, al
        lea r8, [NOT_TABLE]
        mov al, [r8 + rax]
        ret
; ==============================================================
; 07. GATE NAND — IDENT=4
;
; NAND(r,f) = NOT(AND(r,f))
; ==============================================================
KNAND:
        call KAND
        call KNOT
        ret
; ==============================================================
; 08. NAND(NAND) — IDENT=8
;
; n  = NAND(r,f)
; nn = NAND(n,n)
; nn = AND(r,f)
; ==============================================================
KNAND_NAND:
        call KNAND
        mov dl, al
        call KNAND
        ret
; ==============================================================
; 09. NAND(XOR) — IDENT=8
;
; x  = XOR(r,f)
; nx = NAND(x,x)
; nx = NOT(XOR(r,f))
; ==============================================================
KNAND_XOR:
        call KXOR
        mov dl, al
        call KNAND
        ret
; ==============================================================
; 10. GATE OR
; ==============================================================
KOR:
        movzx eax, al
        movzx edx, dl
        lea eax, [eax + eax * 2]
        add eax, edx
        lea r8, [OR_TABLE]
        mov al, [r8 + rax]
        ret
; ==============================================================
; 11. ALTERNATIVE INTERPRETATION
;
; NAND_A = NOT(AND)
; NAND_B = NOT(XOR)
;
; AGREEMENT    -> SAME
; DISAGREEMENT -> U
; ==============================================================
KCONSENSUS:
        cmp al, dl
        je .same
        mov al, U
.same:
        ret
; ==============================================================
; 12. EXECUTION FRAME
; ==============================================================
_start:
        lea r12, [STAGE_INPUT]
        lea r13, [SCH_RUN]
        xor r14d, r14d          ; STAGE_INDEX
        xor r15d, r15d          ; AND_SUM
.next_stage:
        ; ------------------------------------------------------
        ; AND — IDENT=2
        ; ------------------------------------------------------
        mov al, [r12]
        mov dl, [r12 + 1]
        call KAND
        mov [r13 + 0], al
        cmp al, T
        jne .skip_sum
        inc r15b
.skip_sum:
        ; ------------------------------------------------------
        ; XOR — IDENT=2
        ; ------------------------------------------------------
        mov al, [r12]
        mov dl, [r12 + 1]
        call KXOR
        mov [r13 + 1], al
        ; ------------------------------------------------------
        ; NAND — IDENT=4
        ; ------------------------------------------------------
        mov al, [r12]
        mov dl, [r12 + 1]
        call KNAND
        mov [r13 + 2], al
        ; ------------------------------------------------------
        ; NAND(NAND) — IDENT=8
        ; ------------------------------------------------------
        mov al, [r12]
        mov dl, [r12 + 1]
        call KNAND_NAND
        mov [r13 + 3], al
        ; ------------------------------------------------------
        ; NAND(XOR) — IDENT=8
        ; ------------------------------------------------------
        mov al, [r12]
        mov dl, [r12 + 1]
        call KNAND_XOR
        mov [r13 + 4], al
        ; ------------------------------------------------------
        ; INTERPRETATION A
        ;
        ; OR(NOT(AND), NOT(XOR))
        ; ------------------------------------------------------
        mov al, [r13 + 2]
        mov dl, [r13 + 4]
        call KOR
        mov [r13 + 5], al
        ; ------------------------------------------------------
        ; INTERPRETATION B
        ;
        ; Alternative definitions remain distinct.
        ; ------------------------------------------------------
        mov al, [r13 + 2]
        mov dl, [r13 + 4]
        call KCONSENSUS
        mov [r13 + 6], al
        ; ------------------------------------------------------
        ; NEXT STAGE
        ; ------------------------------------------------------
        add r12, 2
        add r13, WIDTH
        inc r14d
        cmp r14d, STAGES
        jb .next_stage
; ==============================================================
; 13. GLOBAL UINT8 ACCUMULATION
; ==============================================================
        mov [AND_SUM], r15b
; ==============================================================
; 14. HALT
;
; Exit 0 describes model completion only.
; ==============================================================
        mov eax, 60
        xor edi, edi
        syscall
; ==============================================================
; EXPECTED LOGICAL OUTPUT
;
; STAGE       r f | a x n nn nx | OR ALT
; --------------------------------------------------------------
; BASH        T T | T F F T  T  | T  U
; PYTHON      T T | T F F T  T  | T  U
; GREP        T T | T F F T  T  | T  U
; GIT_ADD     T T | T F F T  T  | T  U
; GIT_COMMIT  F U | F U T F  U  | T  U
;
; AND_SUM          = 4
; AND_SUM_U8       = 00000100
; AND_SUM_NOT      = 11111011
;
; NAND(NAND)       = AND
; NAND(XOR)        = NOT(XOR)
;
; OR(NAND,NX)      = T for these inputs
; ALTERNATIVE      = U
;
; COMPILATION      = NOT_RUN
; EXECUTION        = NOT_RUN
; ==============================================================
