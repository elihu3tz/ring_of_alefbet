; ============================================================
; NOTEXEC - NASM x86-64 / Windows / MinGW-w64
; HEX -> Hebrew Gematria Analyzer
;
; Build (MSYS2 MinGW64):
; nasm -f win64 notexec_nasm.asm -o notexec_nasm.obj
; gcc -m64 notexec_nasm.obj -o notexec_nasm.exe
;
; Run:
; .\notexec_nasm.exe
;
; Features:
;   HEX / DECIMAL / HEBREW GEMATRIA
;   XOR / NOT(XOR) / NAND / NOT(NAND) / NEG8
;   DIFF / HI / LO / LSB
;   BYTE SUM / DIFF SUM / ROOT CHAIN
;   ALL 65536 INPUT PAIRS VERIFIED
;
; UTF-8 source encoding required.
; ============================================================
default rel
bits 64
extern printf
extern SetConsoleOutputCP
global main
%define UTF8_CP 65001
%define BYTE_COUNT 8
section .data
hex_bytes:
    db 0x4E, 0x4F, 0x54, 0x45
    db 0x58, 0x45, 0x43, 0x01
; ------------------------------------------------------------
; Hebrew gematria values
; ------------------------------------------------------------
gem_values:
    dd 400,300,200,100
    dd 90,80,70,60,50,40,30,20,10
    dd 9,8,7,6,5,4,3,2,1
gem_letters:
    db "תש רקצפעסנמלכיטחזוהדגבא",0
; Each Hebrew character is two UTF-8 bytes.
; Separate table avoids character-index ambiguity.
hebrew_utf8:
    db "ת","ש","ר","ק"
    db "צ","פ","ע","ס","נ","מ","ל","כ","י"
    db "ט","ח","ז","ו","ה","ד","ג","ב","א"
hebrew_zero:
    db "אפס",0
hebrew_15:
    db "טו"
hebrew_16:
    db "טז"
gershayim:
    db 0xD7,0xB4
; ------------------------------------------------------------
; Formatting
; ------------------------------------------------------------
header:
    db 10
    db "==============================================",10
    db " NOTEXEC - NASM HEBREW GEMATRIA ANALYZER",10
    db " x86-64 / Windows / UTF-8",10
    db "==============================================",10,0
section1:
    db 10,"[1] HEX -> DECIMAL -> GEMATRIA",10,0
section2:
    db 10,"[2] XOR / NOT(XOR) / DIFF",10,0
section3:
    db 10,"[3] HI / LO / LSB",10,0
section4:
    db 10,"[4] NUMERIC SIGNATURE",10,0
section5:
    db 10,"[5] SEMANTIC HEBREW ROOTS",10,0
section6:
    db 10,"[6] COMPOSITE OPERATIONS",10,0
section7:
    db 10,"[7] ROOT CHAIN",10,0
section8:
    db 10,"[8] ASCII REPRESENTATION",10,0
section9:
    db 10,"[9] VERIFY ALL 65536 INPUT PAIRS",10,0
section10:
    db 10,"[10] BYTE-BY-BYTE LOGIC",10,0
fmt_byte:
    db "#%u HEX=%02X DEC=%u GEM=",0
fmt_pair:
    db 10,"PAIR %u: %02X -> %02X",10,0
fmt_value:
    db "%s = %d = ",0
fmt_nibble:
    db "#%u HI=%X LO=%X LSB=%u",10,0
fmt_hex:
    db "0x%02X",0
fmt_dec:
    db "%d",0
fmt_str:
    db "%s",0
fmt_signed:
    db "%+d",0
fmt_newline:
    db 10,0
fmt_space:
    db " ",0
fmt_separator:
    db " | ",0
fmt_byte_sum:
    db "BYTE SUM = %d = ",0
fmt_diff_sum:
    db "DIFF SUM = %d = ",0
fmt_lsb:
    db "LSB SEQUENCE = ",0
fmt_root:
    db "%s -> %s (%d)",10,0
fmt_root_sum:
    db "ROOT CHAIN SUM = %d = ",0
fmt_verify:
    db "INPUT PAIRS CHECKED = %u",10
    db "ERRORS = %u",10,0
fmt_ascii:
    db "ASCII = NOTEXEC\x01",10,0
fmt_binary:
    db "%s = %s",10,0
fmt_complete:
    db 10,"ANALYSIS COMPLETE",10,0
msg_verified:
    db "ALL 65536 INPUT PAIRS VERIFIED",10,0
msg_failed:
    db "VERIFICATION FAILED",10,0
label_xor:       db "XOR",0
label_not:       db "NOT(XOR)",0
label_nand:      db "NAND",0
label_notnand:   db "NOT(NAND)",0
label_neg:       db "NEG8(XOR)",0
label_diff:      db "DIFF",0
label_bin_a:     db "BIN A",0
label_bin_b:     db "BIN B",0
label_bin_x:     db "BIN XOR",0
; ------------------------------------------------------------
; Semantic mappings
; Interpretive mappings, not binary decoding.
; ------------------------------------------------------------
root_begin:      db "BEGIN",0
root_repeat:     db "REPEAT",0
root_pair:       db "PAIR",0
root_xor:        db "XOR",0
root_not:        db "NOT",0
root_and:        db "AND",0
root_nand:       db "NAND",0
root_neg8:       db "NEG8",0
root_verified:   db "VERIFIED",0
root_end:        db "END",0
root_error:      db "ERROR",0
root_found:      db "FOUND",0
heb_begin:       db "פתח",0
heb_repeat:      db "חזר",0
heb_pair:        db "זוג",0
heb_xor:         db "בדל",0
heb_not:         db "שלל",0
heb_and:         db "צרף",0
heb_nand:        db "שלל+צרף",0
heb_neg8:        db "הפך",0
heb_verified:    db "בדק",0
heb_end:         db "סים",0
heb_error:       db "שגה",0
heb_found:       db "מצא",0
composite1:
    db "NOT(XOR) = שלל + בדל = 396",10,0
composite2:
    db "NOT(NAND) = שלל + שלל + צרף = 1090",10,0
composite3:
    db "NEG8(XOR) = הפך + בדל = 141",10,0
root_table:
    dq root_begin,heb_begin
    dd 488,0
    dq root_repeat,heb_repeat
    dd 215,0
    dq root_pair,heb_pair
    dd 16,0
    dq root_xor,heb_xor
    dd 36,0
    dq root_not,heb_not
    dd 360,0
    dq root_and,heb_and
    dd 370,0
    dq root_neg8,heb_neg8
    dd 105,0
    dq root_verified,heb_verified
    dd 106,0
    dq root_end,heb_end
    dd 110,0
ROOT_COUNT equ 9
ROOT_ENTRY_SIZE equ 24
section .bss
gem_buffer:
    resb 128
binary_buffer:
    resb 9
byte_sum:
    resd 1
diff_sum:
    resd 1
lsb_sequence:
    resb 9
verification_errors:
    resd 1
section .text
; ============================================================
; print_string
; RCX = zero-terminated UTF-8 string
; ============================================================
print_string:
    sub rsp,40
    mov rdx,rcx
    lea rcx,[fmt_str]
    call printf
    add rsp,40
    ret
; ============================================================
; print_newline
; ============================================================
print_newline:
    sub rsp,40
    lea rcx,[fmt_newline]
    call printf
    add rsp,40
    ret
; ============================================================
; gematria
;
; Input:
;   ECX = signed integer
;
; Output:
;   RAX = pointer to UTF-8 gematria string
;
; Rules:
;   Standard Hebrew gematria
;   15 -> ט״ו
;   16 -> ט״ז
;   Negative -> "-"
;   Zero -> אפס
;
; Notes:
;   Single shared output buffer.
;   Copy/print result before calling again.
; ============================================================
gematria:
    lea rdx,[gem_buffer]
    xor r9d,r9d                 ; Hebrew letter count
    test ecx,ecx
    jnz .nonzero
    lea rax,[hebrew_zero]
    ret
.nonzero:
    test ecx,ecx
    jns .positive
    mov byte [rdx],'-'
    inc rdx
    neg ecx
.positive:
    mov r8d,ecx
    xor r10d,r10d              ; Table index
.next_value:
    cmp r10d,22
    jae .finished_letters
    ; Handle 15 and 16 before tens decomposition.
    cmp r10d,4
    jne .normal_value
    cmp r8d,15
    je .special15
    cmp r8d,16
    je .special16
.normal_value:
    lea r11,[gem_values]
    mov eax,[r11+r10*4]
.check_value:
    cmp r8d,eax
    jb .next_index
    sub r8d,eax
    lea r11,[hebrew_utf8]
    mov ecx,r10d
    shl ecx,1
    add r11,rcx
    mov cl,[r11]
    mov [rdx],cl
    inc rdx
    mov cl,[r11+1]
    mov [rdx],cl
    inc rdx
    inc r9d
    jmp .check_value
.next_index:
    inc r10d
    jmp .next_value
.special15:
    lea r11,[hebrew_15]
    jmp .copy_special
.special16:
    lea r11,[hebrew_16]
.copy_special:
    mov ecx,4
.copy_special_loop:
    mov al,[r11]
    mov [rdx],al
    inc r11
    inc rdx
    dec ecx
    jnz .copy_special_loop
    add r9d,2
    xor r8d,r8d
.finished_letters:
    ; Insert gershayim before last Hebrew letter.
    ; Hebrew letter = two UTF-8 bytes.
    cmp r9d,1
    jbe .terminate
    mov ax,[rdx-2]
    mov [rdx],ax
    mov byte [rdx-2],0xD7
    mov byte [rdx-1],0xB4
    add rdx,2
.terminate:
    mov byte [rdx],0
    lea rax,[gem_buffer]
    ret
; ============================================================
; print_gematria
; ECX = signed integer
; ============================================================
print_gematria:
    sub rsp,40
    call gematria
    mov rdx,rax
    lea rcx,[fmt_str]
    call printf
    add rsp,40
    ret
; ============================================================
; print_labeled_value
;
; RCX = label
; EDX = signed value
; ============================================================
print_labeled_value:
    push r12
    sub rsp,32
    mov r12d,edx
    mov rdx,rcx
    mov r8d,r12d
    lea rcx,[fmt_value]
    call printf
    mov ecx,r12d
    call print_gematria
    call print_newline
    add rsp,32
    pop r12
    ret
; ============================================================
; to_binary
; CL = byte
; RAX = pointer to 8-character binary string
; ============================================================
to_binary:
    lea rdx,[binary_buffer]
    movzx r8d,cl
    mov r9d,8
.loop:
    shl r8b,1
    mov byte [rdx],'0'
    jnc .next
    mov byte [rdx],'1'
.next:
    inc rdx
    dec r9d
    jnz .loop
    mov byte [rdx],0
    lea rax,[binary_buffer]
    ret
; ============================================================
; print_binary
;
; RCX = label
; DL  = byte
; ============================================================
print_binary:
    push r12
    sub rsp,32
    mov r12,rcx
    mov cl,dl
    call to_binary
    lea rcx,[fmt_binary]
    mov rdx,r12
    mov r8,rax
    call printf
    add rsp,32
    pop r12
    ret
; ============================================================
; verify_all_pairs
;
; For every A,B in [0,255]:
;
; XOR8(A,B) = A XOR B
; NOT8(X) = X XOR FF
; NAND8(A,B) = NOT8(A AND B)
; NOT8(NAND8(A,B)) = A AND B
; NOT8(NOT8(XOR8(A,B))) = XOR8(A,B)
;
; 256 * 256 = 65536 combinations.
; ============================================================
verify_all_pairs:
    xor r8d,r8d                ; A
    xor r9d,r9d                ; Error count
.outer:
    xor r10d,r10d              ; B
.inner:
    mov eax,r8d
    xor eax,r10d
    and eax,0xFF               ; XOR
    mov r11d,eax
    not eax
    and eax,0xFF               ; NOT(XOR)
    mov ecx,eax
    not ecx
    and ecx,0xFF
    cmp ecx,r11d
    je .xor_valid
    inc r9d
.xor_valid:
    mov eax,r8d
    and eax,r10d               ; AND
    mov edx,eax
    not eax
    and eax,0xFF               ; NAND
    not eax
    and eax,0xFF               ; NOT(NAND)
    cmp eax,edx
    je .nand_valid
    inc r9d
.nand_valid:
    mov eax,r11d
    not eax
    and eax,0xFF
    xor eax,r11d
    cmp eax,0xFF
    je .complement_valid
    inc r9d
.complement_valid:
    inc r10d
    cmp r10d,256
    jb .inner
    inc r8d
    cmp r8d,256
    jb .outer
    mov [verification_errors],r9d
    ret
; ============================================================
; MAIN
; ============================================================
main:
    push rbp
    mov rbp,rsp
    push r12
    push r13
    push r14
    push r15
    sub rsp,32
    ; Windows console UTF-8.
    mov ecx,UTF8_CP
    call SetConsoleOutputCP
    lea rcx,[header]
    call print_string
; ============================================================
; [1] HEX -> DECIMAL -> GEMATRIA
; ============================================================
    lea rcx,[section1]
    call print_string
    xor r12d,r12d
.hex_loop:
    movzx r13d,byte [hex_bytes+r12]
    lea rcx,[fmt_byte]
    lea edx,[r12+1]
    mov r8d,r13d
    mov r9d,r13d
    call printf
    mov ecx,r13d
    call print_gematria
    call print_newline
    inc r12d
    cmp r12d,BYTE_COUNT
    jb .hex_loop
; ============================================================
; [2] XOR / NOT / DIFF
; ============================================================
    lea rcx,[section2]
    call print_string
    mov r12d,1
.logic_loop:
    movzx r13d,byte [hex_bytes+r12-1]
    movzx r14d,byte [hex_bytes+r12]
    lea rcx,[fmt_pair]
    mov edx,r12d
    mov r8d,r13d
    mov r9d,r14d
    call printf
    ; XOR
    mov r15d,r13d
    xor r15d,r14d
    lea rcx,[label_xor]
    mov edx,r15d
    call print_labeled_value
    ; NOT(XOR)
    mov edx,r15d
    not edx
    and edx,0xFF
    lea rcx,[label_not]
    call print_labeled_value
    ; DIFF = current - previous
    mov edx,r14d
    sub edx,r13d
    lea rcx,[label_diff]
    call print_labeled_value
    inc r12d
    cmp r12d,BYTE_COUNT
    jb .logic_loop
; ============================================================
; [3] HI / LO / LSB
; ============================================================
    lea rcx,[section3]
    call print_string
    xor r12d,r12d
.nibble_loop:
    movzx r13d,byte [hex_bytes+r12]
    mov r14d,r13d
    shr r14d,4
    mov r15d,r13d
    and r15d,0x0F
    lea rcx,[fmt_nibble]
    lea edx,[r12+1]
    mov r8d,r14d
    mov r9d,r15d
    mov eax,r13d
    and eax,1
    mov dword [rsp+32],eax
    ; Allocate space for fifth printf argument.
    ; Current stack has 32-byte shadow space.
    ; Temporarily extend stack while preserving alignment.
    sub rsp,16
    mov [rsp+32],eax
    call printf
    add rsp,16
    inc r12d
    cmp r12d,BYTE_COUNT
    jb .nibble_loop
; ============================================================
; [4] NUMERIC SIGNATURE
; ============================================================
    lea rcx,[section4]
    call print_string
    xor r12d,r12d
    xor r13d,r13d
    lea r14,[lsb_sequence]
.sum_loop:
    movzx eax,byte [hex_bytes+r12]
    add r13d,eax
    and eax,1
    add al,'0'
    mov [r14+r12],al
    inc r12d
    cmp r12d,BYTE_COUNT
    jb .sum_loop
    mov byte [r14+BYTE_COUNT],0
    mov [byte_sum],r13d
    lea rcx,[fmt_byte_sum]
    mov edx,r13d
    call printf
    mov ecx,r13d
    call print_gematria
    call print_newline
    lea rcx,[fmt_lsb]
    call print_string
    lea rcx,[lsb_sequence]
    call print_string
    call print_newline
    ; Telescoping sum:
    ; sum DIFF = last byte - first byte.
    movzx r13d,byte [hex_bytes+7]
    movzx eax,byte [hex_bytes]
    sub r13d,eax
    mov [diff_sum],r13d
    lea rcx,[fmt_diff_sum]
    mov edx,r13d
    call printf
    mov ecx,r13d
    call print_gematria
    call print_newline
; ============================================================
; [5] SEMANTIC ROOTS
; ============================================================
    lea rcx,[section5]
    call print_string
    xor r12d,r12d
    lea r13,[root_table]
.root_loop:
    lea rcx,[fmt_root]
    mov rdx,[r13]
    mov r8,[r13+8]
    mov r9d,[r13+16]
    call printf
    add r13,ROOT_ENTRY_SIZE
    inc r12d
    cmp r12d,ROOT_COUNT
    jb .root_loop
; ============================================================
; [6] COMPOSITE OPERATIONS
; ============================================================
    lea rcx,[section6]
    call print_string
    lea rcx,[composite1]
    call print_string
    lea rcx,[composite2]
    call print_string
    lea rcx,[composite3]
    call print_string
; ============================================================
; [7] ROOT CHAIN SUM
; ============================================================
    lea rcx,[section7]
    call print_string
    xor r12d,r12d
    xor r13d,r13d
    lea r14,[root_table]
.root_sum_loop:
    add r13d,[r14+16]
    add r14,ROOT_ENTRY_SIZE
    inc r12d
    cmp r12d,ROOT_COUNT
    jb .root_sum_loop
    lea rcx,[fmt_root_sum]
    mov edx,r13d
    call printf
    mov ecx,r13d
    call print_gematria
    call print_newline
; ============================================================
; [8] ASCII
; ============================================================
    lea rcx,[section8]
    call print_string
    ; Original bytes:
    ; 4E 4F 54 45 58 45 43 01
    ; N  O  T  E  X  E  C  SOH
    lea rcx,[fmt_ascii]
    call print_string
; ============================================================
; [9] EXHAUSTIVE BOOLEAN VERIFICATION
; ============================================================
    lea rcx,[section9]
    call print_string
    call verify_all_pairs
    lea rcx,[fmt_verify]
    mov edx,65536
    mov r8d,[verification_errors]
    call printf
    cmp dword [verification_errors],0
    jne .verification_failed
    lea rcx,[msg_verified]
    call print_string
    jmp .verification_done
.verification_failed:
    lea rcx,[msg_failed]
    call print_string
.verification_done:
; ============================================================
; [10] BYTE-BY-BYTE LOGIC
; ============================================================
    lea rcx,[section10]
    call print_string
    mov r12d,1
.byte_logic_loop:
    movzx r13d,byte [hex_bytes+r12-1]
    movzx r14d,byte [hex_bytes+r12]
    lea rcx,[fmt_pair]
    mov edx,r12d
    mov r8d,r13d
    mov r9d,r14d
    call printf
    ; XOR
    mov r15d,r13d
    xor r15d,r14d
    lea rcx,[label_xor]
    mov edx,r15d
    call print_labeled_value
    ; NOT(XOR)
    mov edx,r15d
    not edx
    and edx,0xFF
    lea rcx,[label_not]
    call print_labeled_value
    ; NAND(A,B)
    mov edx,r13d
    and edx,r14d
    not edx
    and edx,0xFF
    lea rcx,[label_nand]
    call print_labeled_value
    ; NOT(NAND(A,B)) = A AND B
    mov edx,r13d
    and edx,r14d
    lea rcx,[label_notnand]
    call print_labeled_value
    ; NEG8(XOR) = (-XOR) modulo 256
    mov edx,r15d
    neg edx
    and edx,0xFF
    lea rcx,[label_neg]
    call print_labeled_value
    ; Signed DIFF
    mov edx,r14d
    sub edx,r13d
    lea rcx,[label_diff]
    call print_labeled_value
    ; Binary previous byte
    lea rcx,[label_bin_a]
    mov edx,r13d
    call print_binary
    ; Binary current byte
    lea rcx,[label_bin_b]
    mov edx,r14d
    call print_binary
    ; Binary XOR
    lea rcx,[label_bin_x]
    mov edx,r15d
    call print_binary
    inc r12d
    cmp r12d,BYTE_COUNT
    jb .byte_logic_loop
; ============================================================
; FINISH
; ============================================================
    lea rcx,[fmt_complete]
    call print_string
    xor eax,eax
    add rsp,32
    pop r15
    pop r14
    pop r13
    pop r12
    pop rbp
    ret
; ============================================================
; EXPECTED NUMERIC RESULTS
;
; HEX:
; 4E 4F 54 45 58 45 43 01
;
; DECIMAL:
; 78 79 84 69 88 69 67 1
;
; GEMATRIA:
; ע״ח ע״ט פ״ד ס״ט פ״ח ס״ט ס״ז א
;
; XOR:
; 01 1B 11 1D 1D 06 42
;
; NOT(XOR):
; FE E4 EE E2 E2 F9 BD
;
; DIFF:
; +1 +5 -15 +19 -19 -2 -66
;
; BYTE SUM:
; 535 = תקל״ה
;
; DIFF SUM:
; -77 = -ע״ז
;
; LSB:
; 01010111
;
; SEMANTIC ROOT CHAIN SUM:
; 1806
;
; VERIFICATION:
; ALL 65536 INPUT PAIRS VERIFIED
;
; ============================================================
