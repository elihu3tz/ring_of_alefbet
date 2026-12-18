; ==============================================================
; SCH-K3 / AUTOMATIC IDENT CLASSIFICATION
; FORMAT : NASM / x86_64 / Linux
; ARCH   : UINT8
;
; node.js  inside  Node.jl  inside  node.zig  inside  this file
;
; CODE   : classify(line) over the six input lines. NO WRITE.
; DATA   : section .sch_zig holds node.zig. It is carried, not run.
;          trigger() and the node.js line are part of that data.
;
; BUILD  : nasm -f elf64 SCH-NODE.asm -o SCH-NODE.o
;          ld SCH-NODE.o -o SCH-NODE
; EXIT   : T=0  F=125
; ==============================================================

BITS 64
DEFAULT REL

GLOBAL _start
GLOBAL NODE_ZIG
GLOBAL NODE_ZIG_END
GLOBAL MATRIX

%define N        1
%define IDENT    (1 << N)
%define NOTHING  0
%define CR       13
%define LF       10

SECTION .rodata

; ==============================================================
; 01. TRIGGER
;
; ^Shell cwd was reset to [^\r\n]+$
; ==============================================================

TRIGGER:

        db "Shell cwd was reset to "
TRIGGER_LEN equ $ - TRIGGER

; ==============================================================
; 02. INPUT
; ==============================================================

LINE1:
        db "stack.bundle: roots { 0407364 09ca6a3 }"
LINE1_LEN equ $ - LINE1

LINE2:
        db "main.bundle: roots { 90a9bc2 }"
LINE2_LEN equ $ - LINE2

LINE3:
        db "main-node.bundle: roots { 90a9bc2 }"
LINE3_LEN equ $ - LINE3

LINE4:
        db "run-node-logs.bundle: roots { 90a9bc2 }"
LINE4_LEN equ $ - LINE4

LINE5:
        db "els-r-plumbing.bundle: roots { 231b3f0 }"
LINE5_LEN equ $ - LINE5

LINE6:
        db "Shell cwd was reset to /home/user"
LINE6_LEN equ $ - LINE6

        align 8
LINES:
        dq LINE1, LINE1_LEN
        dq LINE2, LINE2_LEN
        dq LINE3, LINE3_LEN
        dq LINE4, LINE4_LEN
        dq LINE5, LINE5_LEN
        dq LINE6, LINE6_LEN
STAGES equ 6

; ==============================================================
; 03. OUTPUT TEXT
; ==============================================================

HIT:
        db "CHNK|node|", "0" + IDENT, "|classify|cwd|T|"
HIT_LEN equ $ - HIT

MISS:
        db "CHNK|node|U|classify|JL|U|"
MISS_LEN equ $ - MISS

NEWLINE:
        db LF

ROOT_T:
        db "ASSERT|classify(lines[end])==2^N|T", LF
        db "IDENT=", "0" + IDENT, LF
        db "WRITE=0", LF
        db "NODE_ZIG=CARRIED_NOT_RUN", LF
        db "AUTO_ACTIVATE=0", LF
ROOT_T_LEN equ $ - ROOT_T

ROOT_F:
        db "ASSERT|classify(lines[end])==2^N|F", LF
ROOT_F_LEN equ $ - ROOT_F

; ==============================================================
; 04. CARRIER : node.zig { Node.jl { node.js } }
; ==============================================================

SECTION .sch_zig progbits alloc noexec nowrite align=1

NODE_ZIG:

        db "// node.zig : carrier for Node.jl. Data only, nothing here runs it.", 10
        db "pub const node_jl =", 10
        db "    \\# node.jl", 10
        db "    \\# SCH-K3 / AUTOMATIC IDENT CLASSIFICATION", 10
        db "    \\", 10
        db "    \\const N = 1", 10
        db "    \\const IDENT = 2^N", 10
        db "    \\", 10
        db "    \\const TRIGGER = ", 34, "Shell cwd was reset to ", 34, 10
        db "    \\const IGNORE_PATH = ", 34, "/.sch-state/cwd-reset.log", 34, 10
        db "    \\", 10
        db "    \\function classify(line::AbstractString)", 10
        db "    \\    if occursin(r", 34, "^Shell cwd was reset to [^\r\n]+$", 34, ", line)", 10
        db "    \\        return IDENT", 10
        db "    \\    end", 10
        db "    \\", 10
        db "    \\    return nothing", 10
        db "    \\end", 10
        db "    \\", 10
        db "    \\function trigger(", 10
        db "    \\    line::AbstractString,", 10
        db "    \\    root::AbstractString;", 10
        db "    \\    mode::Symbol = :NOT_GITHISTORY", 10
        db "    \\)", 10
        db "    \\", 10
        db "    \\    ident = classify(line)", 10
        db "    \\", 10
        db "    \\    if ident === nothing", 10
        db "    \\        return (", 10
        db "    \\            ident = nothing,", 10
        db "    \\            route = :JL,", 10
        db "    \\            line = line", 10
        db "    \\        )", 10
        db "    \\    end", 10
        db "    \\", 10
        db "    \\    record = (", 10
        db "    \\        ident = ident,", 10
        db "    \\        operation = :CWD_RESET,", 10
        db "    \\        source = :SHELL,", 10
        db "    \\        line = line", 10
        db "    \\    )", 10
        db "    \\", 10
        db "    \\    println(", 34, "CHNK|node|$ident|classify|cwd|T|$line", 34, ")", 10
        db "    \\", 10
        db "    \\    if mode != :NOT_GITHISTORY", 10
        db "    \\        return (", 10
        db "    \\            ident = ident,", 10
        db "    \\            route = :LEDGER,", 10
        db "    \\            record = record", 10
        db "    \\        )", 10
        db "    \\    end", 10
        db "    \\", 10
        db "    \\    state_dir = joinpath(root, ", 34, ".sch-state", 34, ")", 10
        db "    \\    state_log = joinpath(state_dir, ", 34, "cwd-reset.log", 34, ")", 10
        db "    \\    gitignore = joinpath(root, ", 34, ".gitignore", 34, ")", 10
        db "    \\", 10
        db "    \\    mkpath(state_dir)", 10
        db "    \\", 10
        db "    \\    open(state_log, ", 34, "a", 34, ") do io", 10
        db "    \\        println(io, ", 34, "IDENT=$ident|", 34, ", line)", 10
        db "    \\    end", 10
        db "    \\", 10
        db "    \\    entries = isfile(gitignore) ?", 10
        db "    \\        readlines(gitignore) : String[]", 10
        db "    \\", 10
        db "    \\    if !(IGNORE_PATH in entries)", 10
        db "    \\        open(gitignore, ", 34, "a", 34, ") do io", 10
        db "    \\            println(io)", 10
        db "    \\            println(io, ", 34, "# SCH-K3 / IDENT=$ident", 34, ")", 10
        db "    \\            println(io, IGNORE_PATH)", 10
        db "    \\        end", 10
        db "    \\    end", 10
        db "    \\", 10
        db "    \\    println(", 34, "CHNK|node|$ident|trigger|cwd|T|GITIGNORE", 34, ")", 10
        db "    \\", 10
        db "    \\    return (", 10
        db "    \\        ident = ident,", 10
        db "    \\        route = :GITIGNORE,", 10
        db "    \\        record = record", 10
        db "    \\    )", 10
        db "    \\end", 10
        db "    \\", 10
        db "    \\# ── INPUT ──────────────────────────────────────────────", 10
        db "    \\", 10
        db "    \\lines = [", 10
        db "    \\    ", 34, "stack.bundle: roots { 0407364 09ca6a3 }", 34, ",", 10
        db "    \\    ", 34, "main.bundle: roots { 90a9bc2 }", 34, ",", 10
        db "    \\    ", 34, "main-node.bundle: roots { 90a9bc2 }", 34, ",", 10
        db "    \\    ", 34, "run-node-logs.bundle: roots { 90a9bc2 }", 34, ",", 10
        db "    \\    ", 34, "els-r-plumbing.bundle: roots { 231b3f0 }", 34, ",", 10
        db "    \\    ", 34, "Shell cwd was reset to /home/user", 34, 10
        db "    \\]", 10
        db "    \\", 10
        db "    \\# ── CLASSIFICATION / NO WRITE ──────────────────────────", 10
        db "    \\", 10
        db "    \\matrix = [", 10
        db "    \\    (line = line, ident = classify(line))", 10
        db "    \\    for line in lines", 10
        db "    \\]", 10
        db "    \\", 10
        db "    \\@assert classify(lines[end]) == 2^N", 10
        db "    \\", 10
        db "    \\# ── node.js / DATA ONLY / NOT RUN ──────────────────────", 10
        db "    \\", 10
        db "    \\const NODE_JS = raw", 34, "ScriptApp.newTrigger('pardesYmlcTick').timeBased().everyMinutes(5).create();", 34, 10
        db ";", 10
        db 10
        db "pub fn main() void {}", 10
NODE_ZIG_END:

SECTION .bss

; one u8 per line : IDENT or NOTHING
MATRIX:
        resb STAGES

SECTION .text

; ==============================================================
; 05. CLASSIFY
;
; IN  : RSI = line, RDX = length
; OUT : AL  = IDENT | NOTHING
;
; $ also matches before one final LF.
; ==============================================================

CLASSIFY:

        push rsi
        push rdi
        push rcx
        push rdx

        test rdx, rdx
        jz .nothing

        cmp byte [rsi + rdx - 1], LF
        jne .no_final_lf
        dec rdx

.no_final_lf:

        cmp rdx, TRIGGER_LEN
        jbe .nothing

        lea rdi, [TRIGGER]
        mov rcx, TRIGGER_LEN
        repe cmpsb
        jne .nothing

        sub rdx, TRIGGER_LEN
        mov rcx, rdx

.rest:

        mov al, [rsi]
        cmp al, CR
        je .nothing
        cmp al, LF
        je .nothing
        inc rsi
        dec rcx
        jnz .rest

        mov al, IDENT
        jmp .done

.nothing:

        mov al, NOTHING

.done:

        pop rdx
        pop rcx
        pop rdi
        pop rsi
        ret

; ==============================================================
; 06. WRITE TO STDOUT
;
; IN : RSI = bytes, RDX = length
; ==============================================================

PUT:

        push rax
        push rdi
        push rcx
        push r11

        mov eax, 1
        mov edi, 1
        syscall

        pop r11
        pop rcx
        pop rdi
        pop rax
        ret

; ==============================================================
; 07. EXECUTION FRAME / CLASSIFICATION / NO WRITE
; ==============================================================

_start:

        lea r12, [LINES]
        lea r13, [MATRIX]
        xor r14d, r14d

.next_line:

        mov rsi, [r12]
        mov rdx, [r12 + 8]

        call CLASSIFY

        mov [r13 + r14], al

        cmp al, IDENT
        jne .miss

        lea rsi, [HIT]
        mov rdx, HIT_LEN
        call PUT
        jmp .line

.miss:

        lea rsi, [MISS]
        mov rdx, MISS_LEN
        call PUT

.line:

        mov rsi, [r12]
        mov rdx, [r12 + 8]
        call PUT

        lea rsi, [NEWLINE]
        mov rdx, 1
        call PUT

        add r12, 16
        inc r14d
        cmp r14d, STAGES
        jb .next_line

; ==============================================================
; 08. ASSERT classify(lines[end]) == 2^N
; ==============================================================

        cmp byte [r13 + STAGES - 1], IDENT
        jne .assert_f

        lea rsi, [ROOT_T]
        mov rdx, ROOT_T_LEN
        call PUT

        mov eax, 60
        xor edi, edi
        syscall

.assert_f:

        lea rsi, [ROOT_F]
        mov rdx, ROOT_F_LEN
        call PUT

        mov eax, 60
        mov edi, 125
        syscall
