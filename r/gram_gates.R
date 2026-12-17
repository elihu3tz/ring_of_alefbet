#!/usr/bin/env Rscript
# gram gates in the R runtime: the same gates, activation and solve as gram/gates.sh,
# linked to SCH-K3 (the H4 matrices that r/sch_k3.R computes).
# encoding = validity|value: U=00 F=10 T=11 B=01 ; truth order F < U,B < T
args <- commandArgs(trailingOnly = TRUE); OUT <- if (length(args)) args[1] else "out"
V <- c("T", "F", "U", "B")
NOT  <- function(a) if (a == "T") "F" else if (a == "F") "T" else a
AND  <- function(a, b) if (a == "F" || b == "F") "F" else if (a == "T") b else if (b == "T") a else if (a == b) a else "F"
OR   <- function(a, b) NOT(AND(NOT(a), NOT(b)))
NAND <- function(a, b) NOT(AND(a, b))
XOR  <- function(a, b) OR(AND(a, NOT(b)), AND(NOT(a), b))
NOR  <- function(a, b) NOT(OR(a, b))
XNOR <- function(a, b) NOT(XOR(a, b))
G <- list(NOT = NOT, AND = AND, OR = OR, NAND = NAND, XOR = XOR, NOR = NOR, XNOR = XNOR)
ACTIVE <- function(i, g) if (i == 8) (if (g %in% c("NOT", "NAND")) "T" else "F") else if (i %in% c(2, 4)) "T" else "U"
GATE <- function(i, g, ...) if (ACTIVE(i, g) == "T") G[[g]](...) else "U"
PATHBIT <- function(i, r) c("00" = "U", "01" = "T", "10" = "F", "11" = "B")[[paste0(i, r)]]
tbl <- function(g) c(sprintf("%-6s| %s", g, paste(V, collapse = " ")),
                     vapply(V, function(a) sprintf("%-6s| %s", a, paste(vapply(V, function(b) G[[g]](a, b), ""), collapse = " ")), ""))
hadamard <- function(g) {
  f <- vapply(c("00", "01", "10", "11"), function(ab) if (G[[g]](if (substr(ab, 1, 1) == "1") "T" else "F", if (substr(ab, 2, 2) == "1") "T" else "F") == "T") -1 else 1, 0)
  s <- vapply(0:3, function(s) sum(vapply(0:3, function(x) (if (sum(as.integer(intToBits(bitwAnd(s, x)))) %% 2) -1 else 1) * f[x + 1], 0)) / 4, 0)
  sprintf("H4 %-5s%s", g, paste(sprintf(" %5s", format(s, trim = TRUE, drop0trailing = TRUE)), collapse = ""))
}
binok <- function(f) if (all(vapply(c("T", "F"), function(a) all(vapply(c("T", "F"), function(b) f(a, b), TRUE)), TRUE))) "T" else "F"
L <- c("# activation (ident: gates live; inactive = U)",
  vapply(c(2, 4, 8, 3), function(i) paste0("ident ", i, " |", paste0(" ", c("NOT", "AND", "OR", "NAND", "XOR"), "=", vapply(c("NOT", "AND", "OR", "NAND", "XOR"), function(g) ACTIVE(i, g), ""), collapse = "")), ""),
  "", "# NOT (CX)", vapply(V, function(a) paste0("NOT ", a, " = ", NOT(a), " · NOT(NOT ", a, ") = ", NOT(NOT(a))), ""), "")
for (g in c("AND", "OR", "NAND", "XOR")) L <- c(L, paste("#", g), tbl(g), "")
L <- c(L, "# gitignore bit i, repo bit r", vapply(c("00", "01", "10", "11"), function(ir) paste0("i=", substr(ir, 1, 1), " r=", substr(ir, 2, 2), " -> ", PATHBIT(substr(ir, 1, 1), substr(ir, 2, 2))), ""), "",
  "# Hadamard spectra (rows ab, columns s.ab)", vapply(c("AND", "NAND", "XOR", "NOR"), hadamard, ""), "", "# identities on the binary cases")
c1 <- binok(function(a, b) XOR(NAND(a, b), XOR(a, b)) == NOR(a, b)); c2 <- binok(function(a, b) NOT(NAND(a, b)) == AND(a, b))
c3 <- binok(function(a, b) NOT(XOR(a, b)) == XNOR(a, b)); c4 <- binok(function(a, b) NOT(XOR(a, b)) == AND(a, b))
inv <- if (all(vapply(V, function(a) NOT(NOT(a)) == a, TRUE))) "T" else "F"; ina <- GATE(8, "XOR", "T", "T")
all <- if (c1 == "T" && c2 == "T" && c3 == "T" && c4 == "F" && inv == "T" && ina == "U") "T" else "F"
L <- c(L, paste0("CHNK|ל|gram|check|NAND_XOR_eq_NOR|", c1), paste0("CHNK|ל|gram|check|NOT_NAND_eq_AND|", c2),
  paste0("CHNK|ל|gram|check|NOT_XOR_eq_XNOR|", c3), paste0("CHNK|ל|gram|check|NOT_XOR_eq_AND|", c4),
  paste0("CHNK|ל|gram|check|NOT_involution_4_codes|", inv), paste0("CHNK|ל|gram|check|inactive_returns_U|", ina),
  paste0("CHNK|ל|gram|solve|all|", all))
dir.create(OUT, showWarnings = FALSE, recursive = TRUE)
writeLines(enc2utf8(L), file.path(OUT, "gram.R.txt"), useBytes = TRUE)
# link to SCH-K3: the gram AND/XOR tables against SCH-K3 H4 (same order T,F,U,B)
H4_AND <- rbind(c("T","F","U","B"), c("F","F","F","F"), c("U","F","U","F"), c("B","F","F","B"))
H4_XOR <- rbind(c("F","T","U","B"), c("T","F","U","B"), c("U","U","U","F"), c("B","B","F","B"))
m <- function(g) t(vapply(V, function(a) vapply(V, function(b) G[[g]](a, b), ""), character(4)))
lnk <- c(AND = if (all(m("AND") == H4_AND)) "T" else "F", XOR = if (all(m("XOR") == H4_XOR)) "T" else "F")
cat("CHNK|ל|gram|link|SCH-K3.H4.AND|", lnk[["AND"]], "\n", "CHNK|ל|gram|link|SCH-K3.H4.XOR|", lnk[["XOR"]], "\n", sep = "")
cat("CHNK|ל|gram|solve|all|", all, "\n", sep = "")
quit(status = if (all == "T" && all(lnk == "T")) 0 else 1)
