# channel_inverse.R: the owner's inverse search of gate/channel.x (commit 7dbdc9b), on the R runtime.
# The triples, the chains and the target are read from his file as text; nothing of it is executed.
# minimize_scalar(bounds, method='bounded') and R's optimize() are the same Brent search on [0,1].
f <- commandArgs(TRUE)[1]
x <- if (file.exists(f)) readLines(f, warn = FALSE, encoding = "UTF-8") else character()
line <- function(...) { cat(paste("CHNK", ..., sep = "|"), "\n", sep = "") }
if (!any(grepl("^target_output", x))) { line("channel.x", "inverse", "no inverse section in this version", "exit=2"); quit(status = 2) }
num <- function(s) vapply(strsplit(trimws(strsplit(s, ",")[[1]]), "/"), function(p) if (length(p) == 2) as.numeric(p[1]) / as.numeric(p[2]) else as.numeric(p), 0)
const <- list()
for (l in grep("^[A-Z][A-Za-z_]* *= *\\([-0-9./, ]+\\) *$", x, value = TRUE))
  const[[trimws(sub("=.*", "", l))]] <- num(sub(".*\\((.*)\\).*", "\\1", l))
stopifnot(all(lengths(const) == 3), all(c("A","B","C","E","Fv","G","H","I","D_center") %in% names(const)))
L <- function(x) c((1 - x) * (1 - 2 * x), 4 * x * (1 - x), x * (2 * x - 1))
interp <- function(v0, vU, v1, x) { l <- L(x); l[1] * v0 + l[2] * vU + l[3] * v1 }
k <- const; D <- k$D_center
nand_and <- function(x) interp(k$A, k$B, k$C, x)
tof_and  <- function(x) interp(k$Fv, k$B, k$G, x)
h_and    <- function(x) interp(k$E, k$B, k$E, x)
gates <- list(
  "NAND/AND" = nand_and, "NAND/OR" = function(x) nand_and(1 - x), "NAND/NOT" = function(x) interp(nand_and(0), D, nand_and(0), x),
  "H/AND" = h_and, "H/OR" = h_and, "H/NOT" = function(x) interp(D, D, D, x),
  "TOF/AND" = tof_and, "TOF/OR" = function(x) interp(k$H, k$B, k$I, x), "TOF/NOT" = function(x) interp(nand_and(1), D, rev(nand_and(1)), x))
target <- as.numeric(sub(".*= *", "", grep("^target_output", x, value = TRUE)[1]))
rows <- grep('^ *"Chain [0-9]+:.*\\[', x, value = TRUE)
st <- "T"
for (r in rows) {
  q <- regmatches(r, gregexpr('"[^"]+"', r))[[1]]; q <- gsub('"', "", q); ch <- q[-1]
  if (!all(ch %in% names(gates))) { line("channel.x", q[1], "unknown gate", "exit=2"); st <- "U"; next }
  fwd <- function(x0) { for (g in ch) x0 <- gates[[g]](x0)[2]; x0 }
  o <- optimize(function(x0) (fwd(x0) - target)^2, c(0, 1), tol = 1e-8)
  out <- fwd(o$minimum); err <- abs(out - target)
  line("channel.x", "R", q[1], sprintf("x0=%.4f|out=%.4f|target=%.2f|residue=%.4f", o$minimum, out, target, err), if (err < 1e-3) "==" else "!=")
}
line("channel.x", "R", paste0("chains=", length(rows)), if (st == "T") "exit=0" else "exit=2")
quit(status = if (length(rows) && st == "T") 0 else 2)
