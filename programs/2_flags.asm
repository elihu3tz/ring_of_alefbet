; 2. Flags: the CPU's "status lights"
; The same 8 bits can be read as unsigned (0..255) or signed (-128..127).
; The CPU doesn't know which one you meant, so it reports BOTH kinds of overflow:
;   CF (carry)    = the result didn't fit as UNSIGNED
;   OF (overflow) = the result didn't fit as SIGNED

    mov al, 200
    add al, 100     ; 300 > 255  -> CF=1, AL wraps to 44

    mov al, 100
    add al, 100     ; 200 > 127  -> OF=1, AL = 200 = -56 as signed

    mov al, 5
    sub al, 5       ; result 0   -> ZF=1 (zero flag)

    mov al, 3
    cmp al, 7       ; CMP = SUB that throws away the result, keeping only flags
                    ; 3-7 is negative -> SF=1, and borrow -> CF=1
    hlt
