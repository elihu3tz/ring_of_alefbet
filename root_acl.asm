; ============================================================
; ROOT - Language Root Declaration
; File: root_acl.asm
; Architecture: Linux x86-64
; Assembler: NASM
; Owner: elihu3tz@gmail.com
; Root:  elihu3tz@gmail.com
; Date:  2026-12-09
; Version: 1
; ============================================================

BITS 64
default rel

; ============================================================
; 0. LINUX SYSTEM INTERFACE
; ============================================================

%define SYS_write        1
%define SYS_exit         60
%define SYS_geteuid      107
%define SYS_faccessat2   439

%define STDOUT           1
%define STDERR           2

%define LINUX_ROOT_UID   0
%define AT_FDCWD         -100
%define AT_EACCESS       0x200

%define F_OK             0
%define X_OK             1
%define W_OK             2
%define R_OK             4

; ============================================================
; 1. LANGUAGE ROOT IDENTITY
; ============================================================

%define LANG_ROOT_ID     0
%define LANG_OWNER_ID    LANG_ROOT_ID

%define ROOT_VERSION     1
%define ROOT_YEAR        2026
%define ROOT_MONTH       12
%define ROOT_DAY         9

%define ROOT_NO_PARENT   -1

; ============================================================
; 2. FIVE ROOT DOMAINS
; ============================================================

%define ROOT_AUTHORITY   LANG_ROOT_ID
%define ROOT_STRUCTURE   LANG_ROOT_ID
%define ROOT_NAMESPACE   LANG_ROOT_ID
%define ROOT_TRUST       LANG_ROOT_ID
%define ROOT_TREE        LANG_ROOT_ID

; ============================================================
; 3. LANGUAGE ACL PERMISSIONS
; ============================================================

%define ACL_NONE         0x0000

%define ACL_READ         0x0001
%define ACL_DEFINE       0x0002
%define ACL_MODIFY       0x0004
%define ACL_REVOKE       0x0008
%define ACL_DELEGATE     0x0010
%define ACL_NAMESPACE    0x0020
%define ACL_APPROVE      0x0040
%define ACL_VERSION      0x0080

%define ACL_FULL         0x00FF

%define ROOT_ACL         ACL_FULL
%define OWNER_ACL        ROOT_ACL
%define DEFAULT_ACL      ACL_NONE

%define CLAUDE_ACL       ACL_NONE
%define ANTHROPIC_ACL    ACL_NONE

; ============================================================
; 4. ROOT POLICY
; ============================================================

%define ROOT_EXCLUSIVE           1
%define ROOT_SELF_DECLARED       1
%define ROOT_EXTERNAL_AUTHORITY  0

%define ROOT_CHANGE_ONLY         1
%define ROOT_VERSION_REQUIRED    1
%define ROOT_DATE_REQUIRED       1

%define UNAPPROVED_VALID         0
%define ENVIRONMENT_DEPENDENT    0

%define CLAUDE_IS_OWNER          0
%define CLAUDE_IS_AUTHOR         0
%define CLAUDE_IS_PARTNER        0
%define CLAUDE_IS_AUTHORITY      0
%define CLAUDE_WRITING_TOOL      1

; ============================================================
; 5. FUNDAMENTAL FORM
; ============================================================

%define FORM_OUTER_CIRCLES       6
%define FORM_CENTER_CIRCLES      1
%define FORM_DASHED_RINGS        2

%define FORM_HEXAGON_LAYOUT      1
%define FORM_HEXAGON_EDGES       0
%define FORM_OUTER_RING_DASHED   1
%define FORM_CENTER_RING_DASHED  1

%define FORM_PRECEDES_BINARY     1

; ============================================================
; 6. BINARY DOMAIN
; ============================================================

%define BINARY_MIN               0
%define BINARY_MAX               12
%define BINARY_COUNT             13

%define BINARY_LEADING_ZERO      0
%define BINARY_PREFIX            0

%define GROUP_1_COUNT            2
%define GROUP_2_COUNT            2
%define GROUP_3_COUNT            4
%define GROUP_4_COUNT            5

; ============================================================
; 7. DECLARATION BOUNDARIES
; ============================================================

%define GRANTS_LINUX_ROOT        0
%define MODIFIES_DNS_ROOT        0
%define MODIFIES_X509_ROOT       0
%define LEGAL_REGISTRATION       0

; ============================================================
; 8. READ-ONLY ROOT DATA
; ============================================================

section .rodata

    root_identity:
        db "elihu3tz@gmail.com", 0

    owner_identity equ root_identity

    root_date:
        db "2026-12-09", 0

    root_status:
        db "ROOT DECLARATION", 0

    root_version:
        dq ROOT_VERSION

    root_parent:
        dq ROOT_NO_PARENT

    root_path:
        db "/", 0

    ; --------------------------------------------------------
    ; Five root domains - one identity
    ; --------------------------------------------------------

    root_domains:
        dq ROOT_AUTHORITY
        dq ROOT_STRUCTURE
        dq ROOT_NAMESPACE
        dq ROOT_TRUST
        dq ROOT_TREE

    root_domain_count equ ($ - root_domains) / 8

    ; --------------------------------------------------------
    ; Internal ACL declaration
    ; --------------------------------------------------------

    root_permissions:
        dq ROOT_ACL

    owner_permissions equ root_permissions

    default_permissions:
        dq DEFAULT_ACL

    claude_permissions:
        dq CLAUDE_ACL

    anthropic_permissions:
        dq ANTHROPIC_ACL

    ; --------------------------------------------------------
    ; Binary representations - no leading zeros
    ; --------------------------------------------------------

    binary_0:   db "0", 0
    binary_1:   db "1", 0
    binary_2:   db "10", 0
    binary_3:   db "11", 0
    binary_4:   db "100", 0
    binary_5:   db "101", 0
    binary_6:   db "110", 0
    binary_7:   db "111", 0
    binary_8:   db "1000", 0
    binary_9:   db "1001", 0
    binary_10:  db "1010", 0
    binary_11:  db "1011", 0
    binary_12:  db "1100", 0

    align 8

    binary_group_1:
        dq binary_0
        dq binary_1

    binary_group_2:
        dq binary_2
        dq binary_3

    binary_group_3:
        dq binary_4
        dq binary_5
        dq binary_6
        dq binary_7

    binary_group_4:
        dq binary_8
        dq binary_9
        dq binary_10
        dq binary_11
        dq binary_12

    ; --------------------------------------------------------
    ; Runtime messages
    ; --------------------------------------------------------

    msg_declaration:
        db "[ROOT] Language declaration v1", 10
        db "[ROOT] elihu3tz@gmail.com", 10
        db "[OWNER] elihu3tz@gmail.com", 10
        db "[DATE] 2026-12-09", 10

    len_declaration equ $ - msg_declaration

    msg_linux_root:
        db "[LINUX] Effective UID is 0", 10

    len_linux_root equ $ - msg_linux_root

    msg_linux_user:
        db "[LINUX] Effective UID is not 0", 10

    len_linux_user equ $ - msg_linux_user

    msg_boundary:
        db "[POLICY] Language ROOT is independent of OS ROOT", 10

    len_boundary equ $ - msg_boundary

    msg_allow:
        db "[ACL] Filesystem access check passed", 10

    len_allow equ $ - msg_allow

    msg_deny:
        db "[ACL] Access denied or check failed", 10

    len_deny equ $ - msg_deny

    target:
        db "./root_acl.asm", 0

; ============================================================
; 9. EXECUTION
; ============================================================

section .text

global _start

_start:

    ; Display language root declaration.

    lea rsi, [msg_declaration]
    mov edx, len_declaration
    call print_stdout

    ; Check Linux effective UID.
    ; OS identity does not establish language identity.

    mov eax, SYS_geteuid
    syscall

    cmp rax, LINUX_ROOT_UID
    jne .linux_user

.linux_root:

    lea rsi, [msg_linux_root]
    mov edx, len_linux_root
    call print_stdout

    jmp .declare_boundary

.linux_user:

    lea rsi, [msg_linux_user]
    mov edx, len_linux_user
    call print_stdout

.declare_boundary:

    lea rsi, [msg_boundary]
    mov edx, len_boundary
    call print_stdout

.check_filesystem_acl:

    ; Check effective read access to the source file.
    ; This is not authentication of the language owner.

    mov eax, SYS_faccessat2
    mov edi, AT_FDCWD
    lea rsi, [target]
    mov edx, R_OK
    mov r10d, AT_EACCESS
    syscall

    test rax, rax
    jnz .access_denied

.access_granted:

    lea rsi, [msg_allow]
    mov edx, len_allow
    call print_stdout

    xor edi, edi
    jmp terminate

.access_denied:

    mov eax, SYS_write
    mov edi, STDERR
    lea rsi, [msg_deny]
    mov edx, len_deny
    syscall

    mov edi, 1
    jmp terminate

; ============================================================
; 10. SYSTEM PROCEDURES
; ============================================================

print_stdout:

    mov eax, SYS_write
    mov edi, STDOUT
    syscall
    ret

terminate:

    mov eax, SYS_exit
    syscall

section .note.GNU-stack noalloc noexec nowrite progbits