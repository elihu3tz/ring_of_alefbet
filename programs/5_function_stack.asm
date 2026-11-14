; 5. Functions and the stack: factorial(5)
; CALL pushes the return address onto the stack, RET pops it back.
; The stack starts at the top of memory (RSP = 0x10000) and grows DOWN.

    mov rdi, 5          ; first argument goes in RDI (System V / Linux convention)
    call factorial
    hlt                 ; expected: RAX = 120

factorial:
    push rbx            ; we are going to use RBX, so save the caller's value
    mov rax, 1
    mov rbx, rdi
fact_loop:
    cmp rbx, 1
    jle fact_done
    imul rax, rbx       ; rax = rax * rbx
    dec rbx
    jmp fact_loop
fact_done:
    pop rbx             ; restore the caller's RBX
    ret                 ; jump back to right after the CALL
