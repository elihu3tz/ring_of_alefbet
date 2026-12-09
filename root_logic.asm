; ==========================================
; BINARY ROOT LOGIC
; ==========================================

%define ID_MIN               0
%define ID_MAX               12
%define ID_COUNT             13
%define BINARY_GROUP_COUNT   4

; BINARY GROUP 1 - 1 BIT
%define GROUP_1_START        0
%define GROUP_1_END          1
%define GROUP_1_COUNT        2

; BINARY GROUP 2 - 2 BITS
%define GROUP_2_START        2
%define GROUP_2_END          3
%define GROUP_2_COUNT        2

; BINARY GROUP 3 - 3 BITS
%define GROUP_3_START        4
%define GROUP_3_END          7
%define GROUP_3_COUNT        4

; BINARY GROUP 4 - 4 BITS
%define GROUP_4_START        8
%define GROUP_4_END          12
%define GROUP_4_COUNT        5
%define GROUP_4_CAPACITY     8
%define GROUP_4_MISSING      3

; GENERAL BINARY LOGIC
%define GROUP_CAPACITY(k)    (1 << ((k) - 1))
%define GROUP_START(k)       (1 << ((k) - 1))
%define GROUP_END(k)         ((1 << (k)) - 1)

; ==========================================
; ROOT STRUCTURE
; ==========================================

%define ROOT_ID              0
%define OWNER_ID             ROOT_ID
%define ROOT_PARENT          -1

%define ROOT_DECLARATION     1
%define ROOT_SECURITY        2
%define ROOT_COMPARISON      3
%define ROOT_INTEGRATION     4
%define ROOT_AUTHORITY       5
%define ROOT_VALIDATION      6

%define ROOT_STAGE_COUNT     6
%define ROOT_EDGES           0
%define ROOT_DASHED_RINGS    2
%define ROOT_DIRECTION       -1  ; CCW

; ==========================================
; BINARY PARTITION
; ==========================================

%define PARTITION_A_START    2
%define PARTITION_A_END      7
%define PARTITION_A_COUNT    (2 + 4)

%define PARTITION_B_COUNT    (2 + 5)

; TOTAL = 6 + 7 = 13

; ==========================================
; LOGICAL VALIDATION
; ==========================================

%if (GROUP_1_COUNT + GROUP_2_COUNT + GROUP_3_COUNT + GROUP_4_COUNT) != ID_COUNT
    %error "Invalid binary group count"
%endif

%if PARTITION_A_COUNT != ROOT_STAGE_COUNT
    %error "Invalid six-stage partition"
%endif

%if (PARTITION_A_COUNT + PARTITION_B_COUNT) != ID_COUNT
    %error "Invalid total partition"
%endif

; ==========================================
; BINARY PARTITION - GITKEEP / GITNOTE
; ==========================================

%define ROOT_ID              0
%define OWNER_ID             ROOT_ID
%define TOTAL_COUNT          13

; GITKEEP - 6 ELEMENTS
%define GITKEEP_COUNT        6
%define GITKEEP_GROUPS       2, 3
%define GITKEEP_IDS          2, 3, 4, 5, 6, 7
%define GITKEEP_BINARY       10b, 11b, 100b, 101b, 110b, 111b

; GITNOTE - 7 ELEMENTS
%define GITNOTE_COUNT        7
%define GITNOTE_GROUPS       1, 4
%define GITNOTE_IDS          0, 1, 8, 9, 10, 11, 12
%define GITNOTE_BINARY       0b, 1b, 1000b, 1001b, 1010b, 1011b, 1100b

; MEMBERSHIP LOGIC
%define IS_GITKEEP(n)        (((n) >= 2) && ((n) <= 7))
%define IS_GITNOTE(n)        ((((n) >= 0) && ((n) <= 1)) || (((n) >= 8) && ((n) <= 12)))

; VALIDATION
%if (GITKEEP_COUNT + GITNOTE_COUNT) != TOTAL_COUNT
    %error "Invalid partition"
%endif

%define ROOT_ID               0
%define OWNER_ID              ROOT_ID
%define ROOT_PARENT          -1
%define ROOT_EDGES            0
%define ROOT_DASHED_RINGS     2
%define ROOT_DIRECTION       -1

%define ROOT_STAGE_COUNT      6
%define ROOT_TOTAL_COUNT      13

%define GITKEEP_COUNT         6
%define GITKEEP_IDS           2,3,4,5,6,7

%define GITNOTE_COUNT         7
%define GITNOTE_IDS           0,1,8,9,10,11,12

%define EXTERNAL_MOUNT        1
%define MOUNT_READ_ONLY       1
