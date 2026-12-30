# runtime.R <github-receipts.json> <gitnote> <out>: the R runtime. The same normal form as node.js; sha256 as in gate/gitblob.R. exit 0 read, 125 a side is short.
A <- commandArgs(TRUE); C <- c("sha", "date", "msg"); R <- c("databaseId", "status", "conclusion", "createdAt", "displayTitle")
side <- function(f) {
  t <- readChar(f, file.info(f)$size, useBytes = TRUE)
  o <- regmatches(t, gregexpr("\\{[^{}]*\\}", t, useBytes = TRUE))[[1]]
  val <- function(x, k) { m <- regmatches(x, regexpr(sprintf("\"%s\"\\s*:\\s*(\"[^\"]*\"|null|[0-9]+)", k), x, perl = TRUE, useBytes = TRUE)); gsub("^\"|\"$", "", sub("^\"[^\"]*\"\\s*:\\s*", "", m, perl = TRUE, useBytes = TRUE), useBytes = TRUE) }
  pick <- function(K) lapply(o[grepl(sprintf("\"%s\"\\s*:", K[1]), o, perl = TRUE, useBytes = TRUE)], function(x) vapply(K, function(k) val(x, k), ""))
  list(pick(C), pick(R))
}
f <- side(A[1]); g <- side(A[2]); L <- character(); n <- function(x, y) seq_len(min(length(x), length(y)))
rows <- function(s, w, x) vapply(x, function(v) paste(c(s, w, v), collapse = "|"), "")
L <- c(rows("file", "commit", f[[1]]), rows("file", "run", f[[2]]), rows("gitnote", "commit", g[[1]]), rows("gitnote", "run", g[[2]]))
L <- c(L, sprintf("commits|%d/%d", sum(vapply(n(f[[1]], g[[1]]), function(i) all(f[[1]][[i]] == g[[1]][[i]]), NA)), length(f[[1]])),
          sprintf("run ids|%d/%d", sum(vapply(n(f[[2]], g[[2]]), function(i) f[[2]][[i]][1] == g[[2]][[i]][1], NA)), length(f[[2]])))
for (i in n(f[[2]], g[[2]])) for (j in seq_along(R)) { x <- f[[2]][[i]]; y <- g[[2]][[i]]; if (x[j] != y[j]) L <- c(L, sprintf("run %s|%s|file=%s|gitnote=%s", x[1], R[j], x[j], y[j])) }
h <- file(A[3], "wb"); writeLines(L, h, useBytes = TRUE); close(h)
cat(sprintf("CHNK|R|%s|lines=%d|sha256=%s\n", getRversion(), length(L), sub(" .*", "", system2("sha256sum", A[3], stdout = TRUE))))
quit(status = if (all(lengths(c(f, g)) == 10)) 0 else 125)
