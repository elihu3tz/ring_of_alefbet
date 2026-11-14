; 7. The reg/rem logic, on registers.
;
; [T] if reg = rem there is equilibrium -- but it is also a bug: a collision.
; [T] so it splits: rem stays whole, reg -> reg(s), reg(b): small and big.
; [T] if rem = reg(b), reg(s) balances in the middle.
; [T] the rem of reg(b) is reg(s): nesting. And it continues like this.
; [T] bugs are memory: every collision is written to memory and never erased --
;     like cavitation bubbles in the flow.
; [T] what is conserved is closer to momentum than to mass.
; NOTE: the tests below (cmp / jne) are binary cuts -- binary is the real "bug" of the
;       whole computer. "balance never happened" in this program is an artifact of that.
; [T] there is no 0, only min. 2 and 1/2 are a bug.
; [OPEN] split ratio 1/3 : 2/3 via DIV by 3:  reg = 3*s + r  ->  reg(s) = s, reg(b) = reg - s
;
; registers
;   R8  reg          R9  rem          R10 reg(s)       R11 reg(b)
;   R12 depth        R13 bugs         R14 zero-remainder bugs (r = 0: no 0 here)
;   RBP binary bugs (reg(b) = 2 * reg(s))              R15 balances (rem = reg(b))
;   RDI momentum carried by the unsplit parts           RSI bug memory pointer
; memory
;   0x1000  the original reg (the reference)
;   0x2000  bug memory: 24 bytes per bug = depth, reg, DIV remainder

    mov r8, 100              ; reg
    mov r9, 100              ; rem      -- reg = rem
    mov qword [0x1000], 100  ; the reference, kept for the conservation check
    mov rsi, 0x2000
    mov rbx, 3

level:
    cmp r8, r9
    jne done                 ; no collision: nothing splits

    ; [T] the collision is a bug -> memory (never erased)
    mov [rsi], r12           ; depth
    mov [rsi+8], r8          ; reg at the collision
    inc r13

    ; [T] no 0, only min: a reg below 3 cannot split into thirds without a 0
    cmp r8, 3
    jb at_min

    ; [T] the split: rem stays whole, reg -> reg(s), reg(b).  s + b = reg (momentum conserved)
    mov rax, r8
    xor rdx, rdx
    div rbx                  ; rax = s, rdx = r (the DIV remainder)
    mov [rsi+16], rdx        ; the remainder belongs to the bug's memory
    add rsi, 24
    mov r10, rax             ; reg(s)
    mov r11, r8
    sub r11, r10             ; reg(b)
    add rdi, r11             ; reg(b) is not split again: its momentum stays here

    cmp rdx, 0
    jne remainder_ok
    inc r14                  ; remainder 0 -- there is no 0: a bug
remainder_ok:
    mov rax, r10
    add rax, r10
    cmp rax, r11
    jne not_binary
    inc rbp                  ; reg(b) = 2 * reg(s): ratio 2 -- a bug
not_binary:

    ; [T] if rem = reg(b), reg(s) balances in the middle
    cmp r9, r11
    jne no_balance
    inc r15
no_balance:

    ; [T] nesting: rem(reg(b)) = reg(s) -> the same form as reg = rem, one level down
    mov r8, r10              ; reg := reg(s)
    mov r9, r10              ; rem := rem(reg(b)) = reg(s)
    inc r12
    jmp level

at_min:
    add rsi, 24
    add rdi, r8              ; the min keeps its momentum

done:
    cmp rdi, [0x1000]        ; conservation: ZF = 1 if the parts add up to the reference
    hlt
