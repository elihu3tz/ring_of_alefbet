; 1. The register "fossil record"
; One physical 64-bit register, five names -- each from a different era.
; Watch what happens to the upper bits on every write.

    mov rax, 0x1122334455667788   ; full 64 bits        (AMD64, 2003)
    mov al, 0xFF                  ; low 8 bits          (8080/8086 heritage)
    mov ah, 0xEE                  ; bits 8..15          (8086, 1978)
    mov ax, 0x1234                ; low 16 bits         (8086, 1978)
    mov eax, 0xAABBCCDD           ; low 32 bits         (386, 1985)
                                  ; ^ surprise: the top 32 bits become 0!
    hlt
