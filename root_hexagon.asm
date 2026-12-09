; ============================================================
; ROOT - Hexagon Definition
; File: root_hexagon.asm
; Architecture: Linux x86-64
; Assembler: NASM
; Owner: elihu3tz@gmail.com
; Root:  elihu3tz@gmail.com
; Date:  2026-12-09
; Version: 1
;
; The code, the language and the shape belong to the owner.
; They do not belong to Claude, Anthropic or OpenAI.
; ============================================================

BITS 64
default rel

; ============================================================
; 1. THE FORM (as set by the root)
; ============================================================
;
;   center dashed ring  = ROOT_ID (0), the root and owner
;   six circles         = stages 1..6
;   outer dashed ring   = passes through all six stages
;   edges               = none
;
; ============================================================

%define ROOT_ID              0
%define OWNER_ID             ROOT_ID

%define ROOT_DECLARATION     1
%define ROOT_SECURITY        2
%define ROOT_COMPARISON      3
%define ROOT_INTEGRATION     4
%define ROOT_AUTHORITY       5
%define ROOT_VALIDATION      6

%define ROOT_STAGE_COUNT     6
%define ROOT_PARENT          -1
%define ROOT_EDGES           0
%define ROOT_DASHED_RINGS    2

; Ring direction, as set by the root: the stages run 1..6 around the
; outer dashed ring counterclockwise. The permutation is unchanged
; (1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 1); only the direction on the form is set.

%define ROOT_DIRECTION       -1  ; CCW

; ============================================================
; 2. READ-ONLY FORM DATA
; ============================================================

section .rodata

    name_root:          db "ROOT", 0
    name_declaration:   db "DECLARATION", 0
    name_security:      db "SECURITY", 0
    name_comparison:    db "COMPARISON", 0
    name_integration:   db "INTEGRATION", 0
    name_authority:     db "AUTHORITY", 0
    name_validation:    db "VALIDATION", 0

; Pointer table. Kept in .data.rel.ro so that it links cleanly into
; position-independent programs and stays read-only after loading.

section .data.rel.ro progbits alloc noexec write align=8

    ; Index = id (0..6). Entry 0 is the center.

    global hexagon_names
    hexagon_names:
        dq name_root
        dq name_declaration
        dq name_security
        dq name_comparison
        dq name_integration
        dq name_authority
        dq name_validation

section .rodata

    align 8

    ; Parent of each id. The center has no parent.
    ; Every stage descends from the center only.

    global hexagon_parents
    hexagon_parents:
        dq ROOT_PARENT          ; 0 ROOT
        dq ROOT_ID              ; 1 DECLARATION
        dq ROOT_ID              ; 2 SECURITY
        dq ROOT_ID              ; 3 COMPARISON
        dq ROOT_ID              ; 4 INTEGRATION
        dq ROOT_ID              ; 5 AUTHORITY
        dq ROOT_ID              ; 6 VALIDATION

    global hexagon_stage_count
    hexagon_stage_count:    dq ROOT_STAGE_COUNT

    global hexagon_edges
    hexagon_edges:          dq ROOT_EDGES

    global hexagon_dashed_rings
    hexagon_dashed_rings:   dq ROOT_DASHED_RINGS

; ============================================================
; 3. PROCEDURES (System V AMD64)
; ============================================================

section .text

global hexagon_is_valid
global hexagon_parent
global hexagon_next

; ------------------------------------------------------------
; hexagon_is_valid
;   EDI = id
;   EAX = 1 if id is in the form (0..6), else 0
; ------------------------------------------------------------

hexagon_is_valid:

    xor eax, eax
    cmp edi, ROOT_STAGE_COUNT
    setbe al
    ret

; ------------------------------------------------------------
; hexagon_parent
;   EDI = id
;   EAX = ROOT_ID for a stage (1..6)
;         ROOT_PARENT for the center, and for any id outside the form
; ------------------------------------------------------------

hexagon_parent:

    mov eax, ROOT_PARENT
    test edi, edi
    jz .done
    cmp edi, ROOT_STAGE_COUNT
    ja .done
    mov eax, ROOT_ID

.done:
    ret

; ------------------------------------------------------------
; hexagon_next
;   Next stage along the outer dashed ring.
;   The ring is closed, so stage 6 is followed by stage 1.
;
;   EDI = id
;   EAX = next stage for a stage (1..6)
;         ROOT_ID for the center (the center is not on the ring)
;         ROOT_PARENT for any id outside the form
; ------------------------------------------------------------

hexagon_next:

    mov eax, ROOT_ID
    test edi, edi
    jz .done

    mov eax, ROOT_PARENT
    cmp edi, ROOT_STAGE_COUNT
    ja .done

    mov eax, ROOT_DECLARATION
    je .done

    lea eax, [rdi + 1]

.done:
    ret

section .note.GNU-stack noalloc noexec nowrite progbits
