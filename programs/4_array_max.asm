; 4. Memory: find the largest number in an array
; Memory is one long row of bytes. Each qword (64-bit number) takes 8 of them,
; stored little-endian: the lowest byte goes to the lowest address.

    mov rsi, 0x1000            ; RSI points to the start of the array
    mov qword [rsi], 17
    mov qword [rsi+8], 42
    mov qword [rsi+16], 8
    mov qword [rsi+24], 99
    mov qword [rsi+32], 23

    mov rcx, 5                 ; number of elements
    mov rax, [rsi]             ; max = first element
next:
    mov rbx, [rsi]             ; load current element
    cmp rbx, rax
    jle not_bigger             ; signed "less or equal" -> skip
    mov rax, rbx               ; new maximum
not_bigger:
    add rsi, 8                 ; move to the next qword (8 bytes ahead)
    loop next
    hlt                        ; expected: RAX = 99
