; 8. reg/rem as a flow: no decisions at all.
;
; [T] do not decide at all: a decision cuts derivatives and the flow.
; [T] memory forms from collision, not from resolving anything. It collects bugs;
;     nothing is thrown away -- no remainder is discarded.
; [T] the engine of the computer is digital time, and that is all.
; [T] memory also grows passively, tick after tick.
;
; There is not a single conditional jump or compare here. The program never decides to
; stop: an external clock stops it (python emulator.py ... --clock N).
; Values are exact fractions numerator/denominator over one common denominator, so no
; DIV truncation, no remainder thrown away, and no 0.
;
; registers
;   R8  reg (numerator)     R9  rem (numerator)     RBX common denominator
;   R10 reg(s) (numerator)  R11 reg(b) (numerator)  R12 tick     RSI memory
; memory from 0x2000, 40 bytes per tick -- the relations, recorded and never compared:
;   tick, denominator, rem, reg(b), reg(s)

    mov r8, 1             ; reg = 1/1  -- [T] 1 exists: full equivalence
    mov r9, 1             ; rem = 1/1  -- reg = rem: the collision
    mov rbx, 1
    mov rsi, 0x2000

tick:
    ; [T] the collision splits reg; rem stays whole.
    ; [OPEN] split 1/3 : 2/3, at a common denominator that grows by 3
    imul rbx, 3
    mov r10, r8           ; reg(s) = reg / 3
    mov r11, r8
    add r11, r8           ; reg(b) = 2 reg / 3
    imul r9, 3            ; rem stays whole (rewritten over the new denominator)

    ; [T] memory: the relation between rem, reg(b) and reg(s) -- recorded, not decided
    mov [rsi], r12
    mov [rsi+8], rbx
    mov [rsi+16], r9
    mov [rsi+24], r11
    mov [rsi+32], r10
    add rsi, 40

    ; [T] nesting: rem(reg(b)) = reg(s) -- the same form again, one level down
    mov r8, r10
    mov r9, r10
    inc r12
    jmp tick              ; [T] the engine is time
