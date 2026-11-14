; 3. A loop: sum 1 + 2 + ... + 10
; LOOP is hard-wired to RCX -- a leftover from 1978, when CX was the "Count" register.

    mov rax, 0        ; accumulator (the "A" in RAX)
    mov rcx, 10       ; counter     (the "C" in RCX)
again:
    add rax, rcx
    loop again        ; rcx = rcx - 1; if rcx != 0, jump back to 'again'
    hlt               ; expected: RAX = 55
