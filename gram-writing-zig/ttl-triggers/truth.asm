section .rodata

%define null       0b0
%define NOT(x)     (!(x))

%define BOOL(x)    NOT(NOT(x))
%define NOT_BOOL(x) NOT(BOOL(x))

%define REF_MAIN   0b1000
%define IMPORT_KIT 0b0100
%define EXPORT_RAW 0b0010
%define IS_PRIME   0b0001

head_identity:
    db ".git/HEAD", null

ref_identity:
    db "refs/heads/main", null

truth_lut:
    db null         ; 0000
    db null         ; 0001
    db null         ; 0010
    db null         ; 0011
    db null         ; 0100
    db null         ; 0101
    db null         ; 0110
    db null         ; 0111
    db NOT(null)    ; 1000
    db NOT(null)    ; 1001
    db NOT(null)    ; 1010
    db NOT(null)    ; 1011
    db NOT(null)    ; 1100
    db null         ; 1101
    db null         ; 1110
    db null         ; 1111

truth_lut_end:

not_bool_lut:
    db NOT(null)    ; 0000
    db NOT(null)    ; 0001
    db NOT(null)    ; 0010
    db NOT(null)    ; 0011
    db NOT(null)    ; 0100
    db NOT(null)    ; 0101
    db NOT(null)    ; 0110
    db NOT(null)    ; 0111
    db null         ; 1000
    db null         ; 1001
    db null         ; 1010
    db null         ; 1011
    db null         ; 1100
    db NOT(null)    ; 1101
    db NOT(null)    ; 1110
    db NOT(null)    ; 1111

not_bool_lut_end:

bool_complement:
    db null, NOT(null)
    db NOT(null), null

%define NODE_A       0b000
%define NODE_B       0b001
%define NODE_C       0b010
%define NODE_D       0b011
%define NODE_OR      0b100
%define NODE_AND     0b101
%define NODE_NOT     0b110
%define NODE_RESULT  0b111

dag_edges:
    db NODE_C, NODE_OR
    db NODE_D, NODE_OR

    db NODE_B, NODE_AND
    db NODE_OR, NODE_AND

    db NODE_AND, NODE_NOT

    db NODE_A, NODE_RESULT
    db NODE_NOT, NODE_RESULT

dag_edges_end:

dag_edge_size equ 0b10
dag_edge_count equ \
    (dag_edges_end - dag_edges) / dag_edge_size

dag_node_count equ 0b1000
