# base.R <base 85> <e> <out>: the R runtime, through marshal ymlc. e=1 with the envelope: base 15; e=0 without it: base 16.
# Owner, 2026-12-30: "marshal ymlc base15/16 תלוי עם או בלי מעטפת", "זה xor עם השלמת nand על עם בלי מעטפת"; 2026-12-29: "בסיס 15 (status) זה עם חפיפות בסיס בגבול".
# Only NAND is a gate, as in gate/frame.asm. The five bits of the base are NAND(e,e) and four times e: 01111 = 15, 10000 = 16.
A <- commandArgs(TRUE); e <- as.integer(A[2]); NAND <- function(...) as.integer(!all(c(...) == 1L)); XOR <- function(a, b) NAND(NAND(a, NAND(a, b)), NAND(b, NAND(a, b)))
no <- NAND(e, e); bits <- c(no, e, e, e, e); base <- sum(bits * 2^(4:0))
cat(sprintf("CHNK|R|e=%d|NAND(e,e)=%d|XOR=%d|NAND=%d|%s|base=%d|%s\n", e, no, XOR(e, no), NAND(e, no), paste(bits, collapse = ""), base, if (e) "with envelope" else "without envelope"))
al <- utf8ToInt("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&()*+-;<=>?@^_`{|}~")
d <- match(as.integer(readBin(A[1], "raw", file.info(A[1])$size)), al) - 1; p <- -length(d) %% 5
v <- as.vector(85^(4:0) %*% matrix(c(d, rep(84, p)), 5)); if (anyNA(v) || any(v >= 2^32)) quit(status = 125)
x <- as.vector(rbind(v %/% 2^24, v %/% 2^16 %% 256, v %/% 256 %% 256, v %% 256)); x <- x[seq_len(length(x) - p)]
m <- c(0x73, length(x) %/% 256^(0:3) %% 256, x)   # marshal: s, the length, the bytes
D <- strsplit("0123456789ABCDEF", "")[[1]]
if (base == 15) {
  q <- c(m, rep(0, -length(m) %% 6)); w <- as.vector(256^(5:0) %*% matrix(q, 6)); g <- vapply(12:0, function(k) w %/% 15^k %% 15, w)
  t <- paste(D[as.vector(t(g)) + 1], collapse = ""); s <- substring(t, seq(1, nchar(t), 104), pmin(seq(104, nchar(t) + 103, 104), nchar(t)))
  L <- c(".WRITING: YMLC", "", "ARCH: UINT8", "", "ROOT: \"$elihu3tz\"", "", "ENV: \"$els\"", "", "BASE: 15", "", sprintf("BYTES: %d", length(m)), "", "DATA: |", paste0("  ", s), "", ".END: YMLC")
} else L <- paste(D[as.vector(rbind(m %/% 16, m %% 16)) + 1], collapse = "")
h <- file(A[3], "wb"); writeLines(L, h); close(h)
