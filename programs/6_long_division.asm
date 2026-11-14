; 6. Long division in base 2: the binary digits of a fraction
; Every step: remainder * 2, divide by the denominator ->
;   quotient  (RAX) = the next binary digit (0 or 1)
;   remainder (RDX) = what is carried forward to the next step
; Try: 1/2, 1/3, 2/3, 1/6 -- change the two lines below.

    mov r8, 1           ; numerator
    mov rbx, 3          ; denominator
    mov rcx, 8          ; how many binary digits to produce
    xor r9, r9          ; the digits collected so far
digit:
    shl r8, 1           ; remainder * 2
    mov rax, r8
    xor rdx, rdx        ; DIV divides RDX:RAX, so clear the high half
    div rbx             ; RAX = digit, RDX = new remainder
    shl r9, 1
    or r9, rax          ; append the digit to R9
    mov r8, rdx         ; carry the remainder forward
    cmp r8, 0
    je done             ; remainder 0 -> the expansion ends here
    loop digit
done:
    hlt
