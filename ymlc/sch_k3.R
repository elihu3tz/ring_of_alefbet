#!/usr/bin/env Rscript
# SCH-K3 / UINT8 — R runtime port of the SCH-K3 source (STATE / NOT(STATE) / five circuits / H4).
# Base R only. Writes SCH-RUN.u8, NOT-STATE.u8, H4.u8, SCH-K3.circuit.u8 and run.yml into the out dir.
# Every ASSERT is run and recorded (T/F); nothing is activated (autoActivate = 0).
args <- commandArgs(trailingOnly = TRUE)
OUT <- if (length(args)) args[1] else "out/r"
dir.create(OUT, recursive = TRUE, showWarnings = FALSE)

str <- function(v) paste0("<", v, ">")             # <> = STRING, unmarked = NUMBER
IDENT <- list(STATE = 2L, NOT_STATE = 4L, FULL_SRC = 8L)
K3 <- c(U = 0L, F = 1L, T = 2L)
knot <- function(v) switch(v, T = "F", F = "T", U = "U")
kand <- function(a, b) if (a == "F" || b == "F") "F" else if (a == "T" && b == "T") "T" else "U"
u8 <- function(v) { if (v != as.integer(v) || v < 0 || v > 255) stop("UINT8"); as.integer(v) }
not8 <- function(v) bitwXor(u8(v), 0xFFL)

# ── SRC ────────────────────────────────────────────────
SRC <- list(ident = IDENT$FULL_SRC, included = 0L, available = "U", content = NULL)

# ── STATE: IDENT 2 ─────────────────────────────────────
FILES <- list(
  c(str(".github/workflows/ymlc.yml"), str("לא קיים אצלי")),
  c(str("ymlc/ledger.py"), str("לא קיים אצלי")),
  c(str("ledger/"), str("לא קיים אצלי")),
  c(str("SCH-RUN.u8"), str("יוצא, נארז ב־Zig")))
STAGES <- list(
  list(name = str("הקטע כלשונו ב־bash"), ran = 1L, exit = 2L,   desc = str("שגיאת תחביר בשורה 1")),
  list(name = str("Python"),             ran = 1L, exit = 1L,   desc = str("ymlc.yml לא נמצא")),
  list(name = str("grep"),               ran = 1L, exit = 2L,   desc = str("אותו קובץ חסר")),
  list(name = str("git add"),            ran = 1L, exit = 128L, desc = str("ledger לא תואם לאף קובץ")),
  list(name = str("git commit"),         ran = 0L, exit = NA,   desc = str("לא רץ, בגלל &&")))
MISSING <- list(
  c(str("התחלה"), str("שורת הפתיחה שמזינה את ה־Python"), str("python3 - <<'EOF'")),
  c(str("סוף"), str("מירכאות סוגרות להודעת ה־commit"), str('"')))
ENVIRONMENT <- list(
  c(str("מאגר"), str("מאגר ריק בסביבת העבודה")),
  c(str("המאגר שלך"), str("לא נגעתי")),
  c(str("מה חסר להרצה אמיתית"), str("המאגר שבו הקבצים נמצאים")))

result <- function(s) if (s$ran == 0L || is.na(s$exit)) "U" else if (s$exit == 0L) "T" else "F"
failed <- function(s) if (result(s) == "F") 1L else 0L
RAN <- vapply(STAGES, function(s) s$ran, 0L)
FAILED <- vapply(STAGES, failed, 0L)
dot8 <- function(a, b) { if (length(a) != length(b)) stop("DIMENSION_MISMATCH"); u8(sum(vapply(a, u8, 0L) * vapply(b, u8, 0L))) }
PRODUCT <- dot8(RAN, FAILED)

BUFFER <- as.integer(c(unlist(lapply(STAGES, function(s) c(s$ran, if (s$ran == 1L && !is.na(s$exit)) u8(s$exit) else 0L))), PRODUCT))
NUMBERS <- list(
  list(str("בתים בקובץ"), length(BUFFER)), list(str("שלבים"), length(STAGES)),
  list(str("שלבים שרצו"), sum(RAN)), list(str("שלבים שנכשלו"), PRODUCT),
  list(str("commits שנוצרו"), 0L), list(str("קבצים שנוצרו במאגר"), 0L), list(str("תיקונים שעשיתי בקטע"), 0L))

decode <- function(buf) {
  if (length(buf) != 11L) stop("INVALID_LENGTH")
  rows <- lapply(0:4, function(i) {
    ran <- buf[i * 2 + 1]; raw <- buf[i * 2 + 2]
    if (!(ran %in% c(0L, 1L))) stop("INVALID_RUN_FLAG")
    if (ran == 0L && raw != 0L) stop("INVALID_EMPTY_EXIT")
    exit <- if (ran == 1L) raw else NA
    state <- if (ran == 0L) "U" else if (exit == 0L) "T" else "F"
    list(index = i, ran = ran, raw = raw, exit = exit, state = state, notState = knot(state))
  })
  p <- dot8(vapply(rows, function(r) r$ran, 0L), vapply(rows, function(r) as.integer(r$state == "F"), 0L))
  if (p != buf[11]) stop("INVALID_INNER_PRODUCT")
  rows
}
DECODED <- decode(BUFFER)
BYTE_MATRIX <- lapply(seq_along(BUFFER) - 1L, function(i) {
  v <- BUFFER[i + 1]
  list(i, str(toupper(sprintf("%02x", v))), v,
       str(if (i == 10) "מכפלה פנימית" else if (i %% 2 == 0) (if (v == 1) "רץ" else "לא רץ")
           else if (BUFFER[i] == 0) 'ריק, לא "הצליח"' else "קוד יציאה"))
})
STATE <- list(ident = IDENT$STATE, src = SRC$ident, innerProduct = PRODUCT, ran = RAN, failed = FAILED,
              matrix = lapply(DECODED, function(r) list(r$ran, r$exit, K3[[r$state]])), buffer = BUFFER)
NOT_STATE <- list(ident = IDENT$NOT_STATE, operand = STATE$ident, src = SRC$ident,
                  logical = vapply(DECODED, function(r) knot(r$state), ""),
                  matrix = lapply(DECODED, function(r) list(r$ran, r$exit, K3[[knot(r$state)]])),
                  binary = vapply(BUFFER, not8, 0L), execution = str("NOT_RUN"))
exitv <- function(r) if (is.na(r$exit)) str("אין") else r$exit
CHNK <- c(lapply(1:5, function(i) list("CHNK", STATE$ident, "stage", STAGES[[i]]$name, DECODED[[i]]$state, exitv(DECODED[[i]]))),
          lapply(1:5, function(i) list("CHNK", NOT_STATE$ident, "NOT(stage)", STAGES[[i]]$name, knot(DECODED[[i]]$state), exitv(DECODED[[i]]))))
SPECTRAL_MIN <- 300
SPECTRAL <- list(bytes = length(BUFFER), KB = length(BUFFER) / 1000, KiB = length(BUFFER) / 1024,
                 threshold = c(300, 0.3, 0.29296875), ratio = length(BUFFER) / SPECTRAL_MIN,
                 result = if (length(BUFFER) >= SPECTRAL_MIN) "T" else "F")
ROOT <- list(center = list(), identifiers = list(list(2, str("STATE")), list(4, str("NOT(STATE)")), list(8, str("FULL_SRC"))),
             edges = list(list(2, 4, str("NOT")), list(2, 8, str("SRC_REFERENCE")), list(4, 8, str("SRC_REFERENCE"))),
             authorization = "U", autoActivate = 0L)

ASSERTS <- list()
assert <- function(cond, msg) ASSERTS[[length(ASSERTS) + 1]] <<- list(msg, if (isTRUE(cond)) "T" else "F")
assert(length(BUFFER) == 11, "BYTES")
assert(PRODUCT == 4, "INNER_PRODUCT")
assert(BUFFER[9] == 0, "COMMIT_NOT_RUN")
assert(BUFFER[10] == 0, "EMPTY_SLOT")
assert(is.na(DECODED[[5]]$exit), "NOT_EXIT_ZERO")
assert(DECODED[[5]]$state == "U", "UNKNOWN")
assert(NOT_STATE$logical[5] == "U", "NOT_UNKNOWN")
assert(IDENT$NOT_STATE == IDENT$STATE * 2, "IDENT_4")
assert(IDENT$FULL_SRC == IDENT$NOT_STATE * 2, "IDENT_8")
assert(all(vapply(NOT_STATE$binary, not8, 0L) == BUFFER), "NOT_NOT_STATE")
assert(SRC$included == 0, "SRC_NOT_EMBEDDED")
assert(ROOT$autoActivate == 0, "NO_ACTIVATION")

# ── FIVE LOGIC CIRCUITS (the NASM frame, same tables, index = r*3+f, order U,F,T) ──
CU <- 0L; CF <- 1L; CT <- 2L; NM <- c("U", "F", "T")
NAND_T <- c(CU, CF, CU,  CF, CF, CF,  CU, CF, CT)
XOR_T <- c(CU, CU, CU,  CU, CF, CT,  CU, CT, CF)
OR_T  <- c(CU, CU, CT,  CU, CF, CT,  CT, CT, CT)
NOT_T <- c(CU, CT, CF)
tb <- function(t) function(a, d) t[a * 3 + d + 1]
KAND <- tb(NAND_T); KXOR <- tb(XOR_T); KOR <- tb(OR_T); KNOT <- function(a) NOT_T[a + 1]
KNAND <- function(a, d) KNOT(KAND(a, d))
KNAND_NAND <- function(a, d) { n <- KNAND(a, d); KNAND(n, n) }
KNAND_XOR <- function(a, d) { x <- KXOR(a, d); KNAND(x, x) }
KCONS <- function(a, d) if (a == d) a else CU
STAGE_INPUT <- list(c(CT, CT), c(CT, CT), c(CT, CT), c(CT, CT), c(CF, CU))
SNAMES <- c("BASH", "PYTHON", "GREP", "GIT_ADD", "GIT_COMMIT")
SCH_RUN <- t(vapply(STAGE_INPUT, function(p) {
  r <- p[1]; f <- p[2]
  o <- c(KAND(r, f), KXOR(r, f), KNAND(r, f), KNAND_NAND(r, f), KNAND_XOR(r, f))
  c(o, KOR(o[3], o[5]), KCONS(o[3], o[5]))
}, integer(7)))
NAND_SUM <- sum(SCH_RUN[, 1] == CT)
EXPECTED <- rbind(c("T","F","F","T","T","T","U"), c("T","F","F","T","T","T","U"), c("T","F","F","T","T","T","U"),
                  c("T","F","F","T","T","T","U"), c("F","U","T","F","U","T","U"))
CIRCUIT_MATCH <- if (all(matrix(NM[SCH_RUN + 1], 5) == EXPECTED) && NAND_SUM == 4) "T" else "F"
assert(CIRCUIT_MATCH == "T", "CIRCUIT_EXPECTED_OUTPUT")
assert(all(vapply(0:2, function(a) all(vapply(0:2, function(d) KNAND_NAND(a, d) == KAND(a, d), TRUE)), TRUE)), "NAND(NAND)=NAND")
assert(all(vapply(0:2, function(a) all(vapply(0:2, function(d) KNAND_XOR(a, d) == KNOT(KXOR(a, d)), TRUE)), TRUE)), "NAND(XOR)=NOT(XOR)")

# ── H4 / IDENT 8 ───────────────────────────────────────
H4_CODES <- c(U = 0L, F = 1L, T = 2L, B = 3L)
H4_ORDER <- c("T", "F", "U", "B")
H4_NAND <- rbind(c("T","F","U","B"), c("F","F","F","F"), c("U","F","U","F"), c("B","F","F","B"))
H4_XOR <- rbind(c("F","T","U","B"), c("T","F","U","B"), c("U","U","U","F"), c("B","B","F","B"))
hix <- function(a) match(a, H4_ORDER)
hnot <- function(a) c(T = "F", F = "T", U = "U", B = "B")[[a]]
hand <- function(a, b) H4_NAND[hix(a), hix(b)]
hxor <- function(a, b) H4_XOR[hix(a), hix(b)]
hnand <- function(a, b) hnot(hand(a, b))
hnor <- function(a, b) hand(hnot(a), hnot(b))
hor <- function(a, b) hnot(hnor(a, b))
hxnor <- function(a, b) hnot(hxor(a, b))
hmatrix <- function(fn) t(vapply(H4_ORDER, function(a) vapply(H4_ORDER, function(b) fn(a, b), ""), character(4)))
nandxor <- function(a, b) hxor(hnand(a, b), hxor(a, b))
H4_MATRIX <- list(NAND = hmatrix(hand), NAND = hmatrix(hnand), OR = hmatrix(hor), NOR = hmatrix(hnor),
                  XOR = hmatrix(hxor), XNOR = hmatrix(hxnor), NAND_XOR = hmatrix(nandxor))
H4H <- rbind(c(.5, .5, .5, .5), c(.5, -.5, .5, -.5), c(.5, .5, -.5, -.5), c(.5, -.5, -.5, .5))
transform4 <- function(x) { if (length(x) != 4) stop("H4_DIMENSION"); as.vector(H4H %*% x) }
SPEC_SRC <- list(NAND = c(.5, .5, .5, -.5), XOR = c(0, 0, 0, 1))
SPECTRAL_H4 <- list(NAND = transform4(SPEC_SRC$NAND), XOR = transform4(SPEC_SRC$XOR))
H4_BUFFER <- as.integer(c(H4_CODES[t(H4_NAND)], H4_CODES[t(H4_XOR)]))
equivalent <- function(f, g) if (all(hmatrix(f) == hmatrix(g))) "T" else "F"
differences <- function(f, g) { o <- list(); for (x in H4_ORDER) for (y in H4_ORDER) if (f(x, y) != g(x, y)) o[[length(o) + 1]] <- c(x, y, f(x, y), g(x, y)); o }
activeGate <- function(active, gate, a, b) if (active == 1) gate(a, b) else "U"
H4_EVIDENCE <- list(
  c("NAND⊕XOR=NOR", "T", equivalent(nandxor, hnor)),
  c("NOT(NAND)=NAND", "T", equivalent(function(a, b) hnot(hnand(a, b)), hand)),
  c("NOT(XOR)=XNOR", "T", equivalent(function(a, b) hnot(hxor(a, b)), hxnor)),
  c("NOT(XOR)=NAND", "F", equivalent(function(a, b) hnot(hxor(a, b)), hand)),
  c("NOT_INVOLUTION", "T", if (all(vapply(H4_ORDER, function(x) hnot(hnot(x)) == x, TRUE))) "T" else "F"),
  c("INACTIVE_GATE", "U", activeGate(0, hand, "T", "T")))
H4_COUNTEREXAMPLES <- differences(nandxor, hnor)
ALL_H4 <- list(declared = "T", verified = if (all(vapply(H4_EVIDENCE, function(e) e[2] == e[3], TRUE))) "T" else "F")
CHNK_H4 <- lapply(H4_EVIDENCE, function(e) list("CHNK", 8, "H4", e[1], e[3], paste0("declared=", e[2])))

# ── OUTPUT ─────────────────────────────────────────────
wb <- function(name, v) writeBin(as.raw(v), file.path(OUT, name))
wb("SCH-RUN.u8", BUFFER); wb("NOT-STATE.u8", NOT_STATE$binary); wb("H4.u8", H4_BUFFER)
wb("SCH-K3.circuit.u8", c(as.vector(t(SCH_RUN)), NAND_SUM))
q <- function(x) if (is.character(x)) paste0("'", gsub("'", "''", x), "'") else if (length(x) == 1 && is.na(x)) "null" else format(x)
fl <- function(v) paste0("[", paste(vapply(as.list(v), q, ""), collapse = ", "), "]")
Y <- c(".WRITING: YMLC", "RUNTIME: R", paste0("R_VERSION: ", q(R.version.string)),
  "STATE:", paste0("  ident: ", IDENT$STATE), paste0("  buffer: ", fl(BUFFER)),
  paste0("  ran: ", fl(RAN)), paste0("  failed: ", fl(FAILED)), paste0("  innerProduct: ", PRODUCT),
  "  stages:", vapply(seq_along(STAGES), function(i) { s <- STAGES[[i]]; paste0("    - ", fl(list(s$name, s$ran, s$exit, s$desc, DECODED[[i]]$state))) }, ""),
  "  bytes:", vapply(BYTE_MATRIX, function(b) paste0("    - ", fl(b)), ""),
  "  numbers:", vapply(NUMBERS, function(n) paste0("    - ", fl(n)), ""),
  "NOT_STATE:", paste0("  ident: ", IDENT$NOT_STATE), paste0("  logical: ", fl(NOT_STATE$logical)),
  paste0("  binary: ", fl(NOT_STATE$binary)), "  execution: '<NOT_RUN>'",
  "CHNK:", vapply(c(CHNK, CHNK_H4), function(c) paste0("  - ", fl(c)), ""),
  "SPECTRAL:", paste0("  bytes: ", SPECTRAL$bytes), paste0("  ratio: ", SPECTRAL$ratio), paste0("  result: ", SPECTRAL$result),
  "CIRCUITS:", "  columns: [NAND, XOR, NAND, NAND_NAND, NAND_XOR, OR, ALT]",
  vapply(1:5, function(i) paste0("  ", SNAMES[i], ": ", fl(NM[SCH_RUN[i, ] + 1])), ""),
  paste0("  NAND_SUM: ", NAND_SUM), paste0("  NAND_SUM_U8: '", paste(rev(as.integer(intToBits(NAND_SUM))[1:8]), collapse = ""), "'"),
  paste0("  NAND_SUM_NOT: '", paste(rev(as.integer(intToBits(not8(NAND_SUM)))[1:8]), collapse = ""), "'"),
  paste0("  expected_output: ", CIRCUIT_MATCH),
  "H4:", paste0("  buffer: ", fl(H4_BUFFER)),
  "  matrix:", unlist(lapply(names(H4_MATRIX), function(n) c(paste0("    ", n, ":"), apply(H4_MATRIX[[n]], 1, function(r) paste0("      - ", fl(r)))))),
  paste0("  spectral_NAND: ", fl(SPECTRAL_H4$NAND)), paste0("  spectral_XOR: ", fl(SPECTRAL_H4$XOR)),
  "  evidence:", vapply(H4_EVIDENCE, function(e) paste0("    - {op: ", q(e[1]), ", declared: ", e[2], ", verified: ", e[3], "}"), ""),
  "  counterexamples:", if (length(H4_COUNTEREXAMPLES)) vapply(H4_COUNTEREXAMPLES, function(c) paste0("    - ", fl(c)), "") else "    []",
  paste0("  all: {declared: ", ALL_H4$declared, ", verified: ", ALL_H4$verified, "}"),
  "ASSERT:", vapply(ASSERTS, function(a) paste0("  ", a[[1]], ": ", a[[2]]), ""),
  "ROOT:", "  authorization: U", "  autoActivate: 0", ".END: YMLC")
writeLines(enc2utf8(Y), file.path(OUT, "run.yml"), useBytes = TRUE)
cat("SCH-K3 R  BUFFER", sprintf("%02X", BUFFER), " PRODUCT", PRODUCT, " NAND_SUM", NAND_SUM, " CIRCUITS", CIRCUIT_MATCH,
    " H4 verified", ALL_H4$verified, " counterexamples", length(H4_COUNTEREXAMPLES), "\n")
for (e in H4_EVIDENCE) cat("H4", e[1], "declared", e[2], "verified", e[3], "\n")
for (a in ASSERTS) cat("ASSERT", a[[1]], a[[2]], "\n")
