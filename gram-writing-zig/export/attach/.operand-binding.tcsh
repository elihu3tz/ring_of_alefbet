#!/bin/tcsh -f
# ============================================================
# SCH-K3 / OPERAND BINDING
# IDENT: 8
# MODE: AUDIT_ONLY
# SOURCE: USER_REPORT
# ============================================================

set IDENT = 8

set LEFT              = "gram-ring6-node.toxml"
set LEFT_ORIGINAL     = "gram-ring6-node.tomlc"
set LEFT_TYPE         = "CUSTOM_ENVELOPE"
set LEFT_SHA256       = "c86ccb83"
set LEFT_STATE        = T

set RIGHT             = "LC.bin"
set RIGHT_ORIGINAL    = "LC 6.bin"
set RIGHT_TYPE        = "LINK"
set RIGHT_SHA256      = "547fbfc6"
set RIGHT_STATE       = T

set PREVIOUS          = "gram-ring6-node.toxml"
set PREVIOUS_TYPE     = "TCSH"
set PREVIOUS_SCOPE    = "export"
set PREVIOUS_STATE    = F

set BINDING           = U
set EXECUTION         = "NOT_RUN"

set DELETE            = 0
set OVERWRITE         = 0
set AUTO_ACTIVATE     = 0

# ── OPERAND.LEFT ─────────────────────────────────────

echo "CHNK|USER|operand.left|type|$LEFT|T|$LEFT_TYPE"
echo "CHNK|USER|operand.left|origin|$LEFT|T|$LEFT_ORIGINAL"
echo "CHNK|USER|operand.left|rename|$LEFT|T|EXTENSION_ONLY"
echo "CHNK|USER|operand.left|sha256|$LEFT|T|PREFIX=$LEFT_SHA256"
echo "CHNK|USER|operand.left|identity|$LEFT|T|BYTE_IDENTICAL"
echo "CHNK|guard|operand.left|verify|$LEFT|U|FULL_SHA256_NOT_VERIFIED"

# ── OPERAND.RIGHT ────────────────────────────────────

echo "CHNK|USER|operand.right|type|$RIGHT|T|$RIGHT_TYPE"
echo "CHNK|USER|operand.right|origin|$RIGHT|T|$RIGHT_ORIGINAL"
echo "CHNK|USER|operand.right|sha256|$RIGHT|T|PREFIX=$RIGHT_SHA256"
echo "CHNK|USER|operand.right|identity|$RIGHT|T|BYTE_IDENTICAL"
echo "CHNK|guard|operand.right|verify|$RIGHT|U|FULL_SHA256_NOT_VERIFIED"

# ── PREVIOUS ENVELOPE ────────────────────────────────

echo "CHNK|USER|export|classify|$PREVIOUS_SCOPE/$PREVIOUS|F|$PREVIOUS_TYPE"
echo "CHNK|USER|export|preserve|$PREVIOUS_SCOPE/$PREVIOUS|T|NO_DELETE"

# ── OPERAND BINDING ──────────────────────────────────

echo "CHNK|guard|root|bind|operand.left&operand.right|U|UNRESOLVED"
echo "CHNK|guard|root|sha2|operand.left&operand.right|U|NOT_RUN"
echo "CHNK|guard|root|sha256|operand.left&operand.right|U|NOT_RUN"

# ── ROOT ─────────────────────────────────────────────

echo "IDENT=$IDENT"
echo "OPERAND_LEFT=$LEFT"
echo "OPERAND_RIGHT=$RIGHT"
echo "LEFT_STATE=$LEFT_STATE"
echo "RIGHT_STATE=$RIGHT_STATE"
echo "PREVIOUS_STATE=$PREVIOUS_STATE"
echo "BINDING=$BINDING"
echo "EXECUTION=$EXECUTION"
echo "DELETE=$DELETE"
echo "OVERWRITE=$OVERWRITE"
echo "AUTO_ACTIVATE=$AUTO_ACTIVATE"

# ── EXIT / SCH CONVENTION ────────────────────────────

switch ( "$BINDING" )
    case T:
        exit 0
    case F:
        exit 125
    case U:
        exit 2
endsw
