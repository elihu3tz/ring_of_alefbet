#!/bin/tcsh -f

set frame = "CHNK"
set frame_u8 = ( 67 72 78 75 )
set head = $frame_u8[1]

set languages = ( "Zig" "Rust.go" "Julia" "Python3" )

set representations = ( \
    '[] u8' \
    '&[u8]' \
    'Vortex{UInt8}' \
    'bytes int8' \
)

set corrected_representations = ( \
    '[]const u8' \
    '&[u8]' \
    'Vector{UInt8}' \
    'bytes -> int8' \
)

# CHNK|frame|CHNK|4 B|zig,rust,julia,python3
# CHNK|Vortex{UInt8}|F
# CHNK|Rust.gi|F
# CHNK|run|NOT(executed)
