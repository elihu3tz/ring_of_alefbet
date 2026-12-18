; ============================================================
; SCH-VERTICAL.smt
; LOGIC    : K3 / VERTICAL BY BYTE EVIDENCE
; LAYERS   : layer, layer-2
; SOURCE   : one layer's report, as given
; RESCAN   : the same evidence, looked up again in both files
; ============================================================

(set-logic ALL)

(declare-datatypes () ((K3 T F U)))

(declare-datatypes () ((Layer layer layer-2)))

; Three reported channels, two reported look-alikes.

(declare-datatypes () ((Candidate
    LC
    AT_LAYER
    STDOUT
    BRIDGE_DISTANCE
    SETENV_LC_ALL)))

(declare-datatypes () ((Kind BINARY STRUCTURAL OUTPUT FORMULA LOCALE)))

(declare-datatypes () ((Slot SRC_A LC_SLOT SRC_B)))

(declare-datatypes () ((Form ANCHORED_AFTER_EXIT HEREDOC_TO_DEV_NULL)))

; REPORT        : what the layer wrote.
; RESCAN_EXACT  : the same tokens searched as written.
; RESCAN_FOLDED : the same tokens searched ignoring case.

(declare-datatypes () ((Observer REPORT RESCAN_EXACT RESCAN_FOLDED)))

; ============================================================
; KIND
; ============================================================

(declare-fun kind (Candidate) Kind)

(assert (= (kind LC) BINARY))
(assert (= (kind AT_LAYER) STRUCTURAL))
(assert (= (kind STDOUT) OUTPUT))
(assert (= (kind BRIDGE_DISTANCE) FORMULA))
(assert (= (kind SETENV_LC_ALL) LOCALE))

; ============================================================
; EVIDENCE — is the candidate present in the bytes of a layer
; ============================================================

(declare-fun seen (Observer Candidate Layer) Bool)

(assert (seen REPORT LC layer))
(assert (seen REPORT LC layer-2))
(assert (seen REPORT AT_LAYER layer))
(assert (seen REPORT AT_LAYER layer-2))
(assert (seen REPORT STDOUT layer))
(assert (seen REPORT STDOUT layer-2))
(assert (seen REPORT BRIDGE_DISTANCE layer))
(assert (not (seen REPORT BRIDGE_DISTANCE layer-2)))
(assert (not (seen REPORT SETENV_LC_ALL layer)))
(assert (seen REPORT SETENV_LC_ALL layer-2))

(assert (seen RESCAN_EXACT LC layer))
(assert (seen RESCAN_EXACT LC layer-2))
(assert (seen RESCAN_EXACT AT_LAYER layer))
(assert (seen RESCAN_EXACT AT_LAYER layer-2))
(assert (seen RESCAN_EXACT STDOUT layer))
(assert (seen RESCAN_EXACT STDOUT layer-2))
(assert (seen RESCAN_EXACT BRIDGE_DISTANCE layer))
(assert (not (seen RESCAN_EXACT BRIDGE_DISTANCE layer-2)))
(assert (not (seen RESCAN_EXACT SETENV_LC_ALL layer)))
(assert (seen RESCAN_EXACT SETENV_LC_ALL layer-2))

; Ignoring case, bridge_distance is in both files.

(assert (seen RESCAN_FOLDED LC layer))
(assert (seen RESCAN_FOLDED LC layer-2))
(assert (seen RESCAN_FOLDED AT_LAYER layer))
(assert (seen RESCAN_FOLDED AT_LAYER layer-2))
(assert (seen RESCAN_FOLDED STDOUT layer))
(assert (seen RESCAN_FOLDED STDOUT layer-2))
(assert (seen RESCAN_FOLDED BRIDGE_DISTANCE layer))
(assert (seen RESCAN_FOLDED BRIDGE_DISTANCE layer-2))
(assert (not (seen RESCAN_FOLDED SETENV_LC_ALL layer)))
(assert (seen RESCAN_FOLDED SETENV_LC_ALL layer-2))

; ============================================================
; VERTICAL — a channel has evidence on both sides
; ============================================================

(define-fun channel ((o Observer) (c Candidate)) Bool
    (and (seen o c layer) (seen o c layer-2)))

(define-fun one-sided ((o Observer) (c Candidate)) Bool
    (xor (seen o c layer) (seen o c layer-2)))

(define-fun count-channels ((o Observer)) Int
    (+
        (ite (channel o LC) 1 0)
        (ite (channel o AT_LAYER) 1 0)
        (ite (channel o STDOUT) 1 0)
        (ite (channel o BRIDGE_DISTANCE) 1 0)
        (ite (channel o SETENV_LC_ALL) 1 0)))

; ============================================================
; @LAYER 01-03 — same slots, different form
; ============================================================

(declare-fun slot-bytes (Layer Slot) Int)

(assert (= (slot-bytes layer SRC_A) 815))
(assert (= (slot-bytes layer LC_SLOT) 4))
(assert (= (slot-bytes layer SRC_B) 2704))
(assert (= (slot-bytes layer-2 SRC_A) 815))
(assert (= (slot-bytes layer-2 LC_SLOT) 4))
(assert (= (slot-bytes layer-2 SRC_B) 2704))

(declare-fun form (Layer) Form)

(assert (= (form layer) ANCHORED_AFTER_EXIT))
(assert (= (form layer-2) HEREDOC_TO_DEV_NULL))

; The slot header carries a sha256 in layer, none in layer-2.

(declare-fun slot-hash (Layer) Bool)

(assert (slot-hash layer))
(assert (not (slot-hash layer-2)))

; The LC hash string itself is present in both files.

(declare-fun lc-hash-string (Layer) Bool)

(assert (lc-hash-string layer))
(assert (lc-hash-string layer-2))

; How many times the 4 bytes occur, by rescan.
; The report does not give a count.

(declare-fun lc-occurrences (Layer) Int)

(assert (= (lc-occurrences layer) 1))
(assert (= (lc-occurrences layer-2) 2))

; ============================================================
; NAME — LC_ALL begins like LC
; ============================================================

(define-fun name-begins-LC ((c Candidate)) Bool
    (or (= c LC) (= c SETENV_LC_ALL)))

; ============================================================
; THE OTHER VERTICAL — links declared in SCH-STACK.hxml
; No mapping between the two is given.
; ============================================================

(declare-datatypes () ((Link RUNTIME NOT_LINK COORDINATION REMOTE)))

(declare-fun maps-to (Candidate) Link)

; ============================================================
; 01. THREE CHANNELS
; ============================================================

(echo "01 THREE_CHANNELS              expected unsat")
(push 1)
    (assert
        (not
            (and
                (= (count-channels REPORT) 3)
                (channel REPORT LC)
                (channel REPORT AT_LAYER)
                (channel REPORT STDOUT))))
    (check-sat)
(pop 1)

; ============================================================
; 02. THE TWO LOOK-ALIKES ARE ONE-SIDED
; ============================================================

(echo "02 LOOK_ALIKES_ONE_SIDED       expected unsat")
(push 1)
    (assert
        (not
            (and
                (one-sided REPORT BRIDGE_DISTANCE)
                (one-sided REPORT SETENV_LC_ALL)
                (not (channel REPORT BRIDGE_DISTANCE))
                (not (channel REPORT SETENV_LC_ALL)))))
    (check-sat)
(pop 1)

; ============================================================
; 03. SAME SLOTS IN BOTH LAYERS
; ============================================================

(echo "03 SLOTS_SAME_BYTES            expected unsat")
(push 1)
    (assert
        (exists ((s Slot))
            (not (= (slot-bytes layer s) (slot-bytes layer-2 s)))))
    (check-sat)
(pop 1)

(echo "04 SLOT_SUM_3523               expected unsat")
(push 1)
    (assert
        (not
            (=
                (+ (slot-bytes layer SRC_A)
                   (slot-bytes layer LC_SLOT)
                   (slot-bytes layer SRC_B))
                3523)))
    (check-sat)
(pop 1)

; ============================================================
; 05. SAME CONTENT, DIFFERENT FORM
; ============================================================

(echo "05 FORMS_DIFFER                expected unsat")
(push 1)
    (assert (= (form layer) (form layer-2)))
    (check-sat)
(pop 1)

(echo "06 SLOT_HASH_ONLY_IN_LAYER     expected unsat")
(push 1)
    (assert
        (not (and (slot-hash layer) (not (slot-hash layer-2)))))
    (check-sat)
(pop 1)

; ============================================================
; 07. LC IS A CHANNEL AND ALSO A SLOT OF ANOTHER CHANNEL
; ============================================================

(echo "07 LC_CHANNEL_AND_SLOT         expected unsat")
(push 1)
    (assert
        (not
            (and
                (channel REPORT LC)
                (channel REPORT AT_LAYER)
                (= (slot-bytes layer LC_SLOT) 4)
                (= (slot-bytes layer-2 LC_SLOT) 4)
                (lc-hash-string layer)
                (lc-hash-string layer-2))))
    (check-sat)
(pop 1)

; ============================================================
; 08. A SIMILAR NAME IS NOT EVIDENCE
; ============================================================

(echo "08 NAME_IS_NOT_EVIDENCE        expected sat")
(push 1)
    (assert
        (exists ((c Candidate))
            (and
                (name-begins-LC c)
                (not (channel REPORT c))
                (not (= (kind c) (kind LC))))))
    (check-sat)
(pop 1)

; ============================================================
; 09. THE REPORT HOLDS UNDER AN EXACT RESCAN
; ============================================================

(echo "09 REPORT_EQUALS_EXACT_RESCAN  expected unsat")
(push 1)
    (assert
        (exists ((c Candidate) (l Layer))
            (not (= (seen REPORT c l) (seen RESCAN_EXACT c l)))))
    (check-sat)
(pop 1)

; ============================================================
; 10. IGNORING CASE, ONE LOOK-ALIKE GAINS A SECOND SIDE
; ============================================================

(echo "10 FOLDED_DIFFERS_ONLY_BRIDGE  expected unsat")
(push 1)
    (assert
        (exists ((c Candidate))
            (and
                (not (= c BRIDGE_DISTANCE))
                (not (= (channel REPORT c) (channel RESCAN_FOLDED c))))))
    (check-sat)
(pop 1)

(echo "11 FOLDED_HAS_FOUR             expected unsat")
(push 1)
    (assert
        (not
            (and
                (= (count-channels RESCAN_FOLDED) 4)
                (channel RESCAN_FOLDED BRIDGE_DISTANCE))))
    (check-sat)
(pop 1)

; ============================================================
; 12-13. MAPPING TO THE DECLARED LINKS IS U
;        Both a mapping and its negation are satisfiable.
; ============================================================

(echo "12 STDOUT_IS_COORDINATION      expected sat")
(push 1)
    (assert (= (maps-to STDOUT) COORDINATION))
    (check-sat)
(pop 1)

(echo "13 STDOUT_IS_NOT_COORDINATION  expected sat")
(push 1)
    (assert (not (= (maps-to STDOUT) COORDINATION)))
    (check-sat)
(pop 1)

; ============================================================
; 14. TABLE
; ============================================================

(echo "14 TABLE                       expected sat")
(check-sat)

(get-value
    (
        (count-channels REPORT)
        (count-channels RESCAN_EXACT)
        (count-channels RESCAN_FOLDED)

        (channel REPORT BRIDGE_DISTANCE)
        (channel RESCAN_FOLDED BRIDGE_DISTANCE)

        (lc-occurrences layer)
        (lc-occurrences layer-2)

        (form layer)
        (form layer-2)
    ))

; CANDIDATE       | layer | layer-2 | CHANNEL
; ---------------------------------------------
; LC              | T     | T       | T
; @LAYER 01-03    | T     | T       | T
; STDOUT          | T     | T       | T
; BRIDGE_DISTANCE | T     | F       | F     (T ignoring case)
; setenv LC_ALL C | F     | T       | F
;
; Nothing here was executed. Evidence is presence in bytes.
