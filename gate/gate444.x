@FORMAT .x
@STATUS BIT15
@GATE 444
@TOPOLOGY OCTOPUS
@MODE READ_ONLY

@REGISTER
[ARCH = UINT8]
[IDENT = 8]
[PAYLOAD = q[0..6]]
[CONTROL = q[7]]
[444 = error metadata]

@INPUT
[LOADER_RESULT = observed receipt]
[REF_STATE = station metadata]
[ACK = U]

@LOGIC
NAND(...x) := IF(F IN x, T,
              IF(U IN x, U, F))

HEADER_VALID := IF(LOADER_RESULT == "invalid ELF header", F,
               IF(LOADER_RESULT == "loaded", T, U))

G444 := NAND(HEADER_VALID, HEADER_VALID)

@RETURN
IF G444 == T:
    return ERROR=444, STATUS=LOAD_FAILED, DETAIL="invalid ELF header"

IF G444 == F:
    return STATUS=LOADED

return G444=U, LOADER_RESULT=UNRESOLVED

@POLICY
[open_tel = F]
[wake = F]
[push = F]

@ADD NODE HEX7
@MODE READ_ONLY

HEX7(i0, i1, i2, i3, i4, i5):
    RIM := [i0, i1, i2, i3, i4, i5]
    RIM_EDGES := [i0--i1, i1--i2, i2--i3, i3--i4, i4--i5, i5--i0]

    NODE CENTER
        POSITION = 7
        INODE = U
        SPOKES = [CENTER--i0, CENTER--i1, CENTER--i2,
                  CENTER--i3, CENTER--i4, CENTER--i5]
        ACK = U
    END_NODE
END_HEX7

CHNK|HEX7|CENTER_DEFINED
CHNK|RUN|NOT_EXECUTED
