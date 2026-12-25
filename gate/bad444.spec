@FORMAT BAD 444
@STATUS BIT15
@TOPOLOGY OCTOPUS
@MODE READ_ONLY

@BEGIN frame.asm
; frame.asm — NAND DSL / OCTOPUS / READ_ONLY

ARCH UINT8
IDENT 8
STATUS BIT15
ROOT "@elihu3tz"

QREG q[8]
CREG c[8]

PAYLOAD q[0..6]
CONTROL q[7]

NAND(...x) := IF(F IN x, T,
              IF(U IN x, U, F))

XOR(a,b)   := NAND(
                  NAND(a, NAND(a,b)),
                  NAND(b, NAND(a,b))
              )

NAND(...x)  := NAND(NAND(...x), NAND(...x))

NOT(a)     := NAND(a,a)

GATES   := []
MEASURE := []

; INODE and REF_STATE are routing metadata.
; PAYLOAD remains opaque. CONTROL has no assigned action.

REPOSITORY := "elihu3tz/ring_of_alefbet"
GITHUB_HTTP := "https://github.com/" + REPOSITORY
GITHUB_REST := "https://api.github.com/repos/" + REPOSITORY

RADIX27 := "אבגדהוזחטיךכלםמןנסעףפץצקרשת"
RING22  := "אבגדהוזחטיכלמנסעפצקרשת"
GAPS5   := [ך, ם, ן, ף, ץ]

INODE(glyph) := HEX2(0xE0 + INDEX(RADIX27, glyph))
GAP_ADDRESS := T
GAP_TERMINAL := F
GAP_RING_EDGE := F

OCTOPUS HUB RASPBERRY_PI
OCTOPUS ARM 1 ESP_TERMINALS [א, ב, ג]
OCTOPUS ARM 2 ESP_TERMINALS [ד, ה, ו]
OCTOPUS ARM 3 ESP_TERMINALS [ז, ח, ט]
OCTOPUS ARM 4 ESP_TERMINALS [י, כ, ל]
OCTOPUS ARM 5 ESP_TERMINALS [מ, נ, ס]
OCTOPUS ARM 6 ESP_TERMINALS [ע, פ, צ]
OCTOPUS ARM 7 ESP_TERMINALS [ק, ר]
OCTOPUS ARM 8 ESP_TERMINALS [ש, ת]

; STATION glyph, inode, route kind, snapshot ref state, snapshot SHA
STATION א, E0, AGENT,  T, "eb3ab3f8c3d91f4eeea3ee9f232a2ddf845e899b"
STATION ב, E1, AGENT,  T, "a160b301504120e0f31a38e9602c87524a45c5ac"
STATION ג, E2, AGENT,  T, "915f696543b5b4891b8c7de0263b80170134274e"
STATION ד, E3, AGENT,  T, "372e2494c52c0a039f6c185afe32b31f80de35a2"
STATION ה, E4, AGENT,  T, "f253c4058b8e81ece15c2979216eaefe2d68cd78"
STATION ו, E5, AGENT,  T, "9dcd2d7affea729d9077bb3a2eabb93f4d542a38"
STATION ז, E6, AGENT,  T, "cdb316b2c397327e241b119ea3e194f35ebc2"
STATION ח, E7, AGENT,  T, "be28e1c2f2173c341d14086c9a546e27e74a3806"
STATION ט, E8, AGENT,  T, "7d9ceaf7926e3178cb4ecf1a455a2e6065b663bf"
STATION י, E9, AGENT,  T, "da17105207afb6b76c115a5041d99b6405227788"
STATION כ, EB, AGENT,  T, "558cf6d44cf86adb18b1ee1be6c8ed63b7e785a3"
STATION ל, EC, BRANCH, T, "b806cbb"
STATION מ, EE, BRANCH, T, "c536845"
STATION נ, F0, BRANCH, T, "d114cf0"
STATION ס, F1, BRANCH, T, "0454a87"
STATION ע, F2, AGENT,  T, "309f665aad91e5dfb7748479ffab2ea1923b944d"
STATION פ, F4, BRANCH, T, "be03739"
STATION צ, F6, BRANCH, T, "efa6f4e"
STATION ק, F7, BRANCH, T, "9918908"
STATION ר, F8, AGENT,  T, "e66f46582d607e65021326639dafd6011d9b0b7f"
STATION ש, F9, BRANCH, T, "e904398"
STATION ת, FA, BRANCH, T, "586d5b7"

PCT(g)          := PERCENT_ENCODE_UTF8(g)
AGENT_REF(g)    := "refs/agents/" + g + "/head"
BRANCH_REF(g)   := "refs/heads/" + g
AGENT_REST(g)   := GITHUB_REST + "/git/ref/agents/" + PCT(g) + "/head"
BRANCH_REST(g)  := GITHUB_REST + "/git/ref/heads/" + PCT(g)
COMMIT_HTTP(s)  := GITHUB_HTTP + "/commit/" + s
BRANCH_HTTP(g)  := GITHUB_HTTP + "/tree/" + PCT(g)

CHANNEL MSG
    TRANSPORT HTTP_RESPONSE_BODY
    ENVELOPE "[MSG]"
        GLYPH     = glyph
        INODE     = INODE(glyph)
        REF       = expected_ref
        REF_STATE = ref_state
        COMMIT    = commit_or_empty
        TEL       = TEL_WIRE(glyph)
        ACK       = U
    END_ENVELOPE "[END]"

CHANNEL TEL
    TEL_DISPLAY(g) := "tel:///" + g
    TEL_WIRE(g)    := "tel:///" + PCT(g)
    TEL_REVERSE(p) := PERCENT_DECODE_UTF8(p)
    DISPATCH F

CHANNEL SEAM.BIDI
    FORWARD  ESP_TERMINAL -> RASPBERRY_PI -> GITHUB_REST
    BACKWARD GITHUB_REST -> RASPBERRY_PI -> ESP_TERMINAL
    REMOTE_WRITE F

; Handler definition. Snapshot T stays separate from a current observation.
HANDLER "GET /v1/stations/{glyph}/frame"
    station := LOOKUP_STATION(glyph)
    IF station IS MISSING THEN RETURN HTTP 404

    IF station.route == AGENT THEN
        expected_ref := AGENT_REF(glyph)
        rest_url     := AGENT_REST(glyph)
    ELSE
        expected_ref := BRANCH_REF(glyph)
        rest_url     := BRANCH_REST(glyph)
    ENDIF

    response := HTTP_GET_READ_ONLY(rest_url)

    IF response.status == 200
       NAND response.ref == expected_ref
       NAND response.object.type == "commit"
       NAND response.object.sha IS PRESENT THEN
        ref_state := T
        commit_or_empty := response.object.sha
    ELSE
        ref_state := U
        commit_or_empty := ""
        reason := response.status_or_transport_error
    ENDIF

    RETURN MSG
END_HANDLER

TERMINAL ESP
    REQUEST "GET /v1/stations/{glyph}/frame"
    DISPLAY [GLYPH, INODE, TEL, REF_STATE, COMMIT, ACK]
    CACHE last_received_frame
    ON_HUB_UNAVAILABLE
        DISPLAY last_received_frame IF PRESENT
        FRESHNESS STALE
        CURRENT_REF_STATE U
    END
END_TERMINAL

POLICY READ_ONLY T
POLICY ACK_FROM_REF F
POLICY OPEN_TEL F
POLICY SEND_MSG_TO_AGENT F
POLICY WAKE F
POLICY PUSH F

CHNK|kernel8|U
CHNK|elf7|U
CHNK|DEPLOYMENT|NOT_RUN
CHNK|RUN|NOT_EXECUTED
CHNK|END
@END frame.asm

@BEGIN gate444.x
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
