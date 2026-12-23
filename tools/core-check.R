#!/usr/bin/env Rscript
# core-check.R — applies CORE.cells to exp710/cells/*.cells. Base R only. Read-only.
# usage: Rscript core-check.R <checkout of core/ymlc.pack>
invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))
a <- commandArgs(trailingOnly = TRUE); root <- if (length(a)) a[1] else "."
out <- function(...) cat(paste(c("CHNK", "core-check", ...), collapse = "|"), "\n", sep = "")
rules <- readLines(file.path(root, "CORE.cells"), warn = FALSE)
rules <- sub("[[:space:]]+#.*$", "", rules[grepl("^[a-z0-9.]+=", rules)])
kv <- setNames(sub("^[^=]+=", "", rules), sub("=.*$", "", rules))
out("clock", "UTC", format(Sys.time(), "%Y-%m-%dT%H:%M:%SZ", tz = "UTC"))
out("rules", length(kv), paste(names(kv), collapse = ","))
outw <- trimws(strsplit(kv[["out"]], ",")[[1]])
files <- list.files(file.path(root, "exp710", "cells"), pattern = "\\.cells$", full.names = TRUE)
out("cells", length(files))
facts <- list(); joins <- list(); bad <- 0; tz <- c(utc = 0, local = 0, unmarked = 0, U = 0)
for (f in files) {
  L <- enc2utf8(sub("\\.cells$", "", basename(f))); x <- readLines(f, warn = FALSE, encoding = "UTF-8")
  for (i in seq_along(x)) {
    p <- strsplit(x[i], "|", fixed = TRUE)[[1]]
    if (length(p) < 3 || p[1] != "CHNK" || !(p[3] %in% c("timeline", "join"))) next
    id <- paste0(L, ":", i); k3 <- p[length(p)]; why <- character()
    if (p[2] != L) why <- c(why, "not own cell")
    if (!(k3 %in% c("T", "U", "F"))) why <- c(why, "k3")
    hit <- outw[vapply(outw, function(w) grepl(sub("s$", "", w), x[i], ignore.case = TRUE), TRUE)]
    if (length(hit)) why <- c(why, paste0("OUT:", paste(hit, collapse = "+")))
    if (p[3] == "timeline") {
      if (length(p) != 8 || !startsWith(p[7], "src=") || nchar(p[7]) <= 4) why <- c(why, "format/src")
      tm <- if (length(p) >= 4) p[4] else ""
      if (grepl("^[0-2][0-9]:[0-5][0-9]Z$", tm)) tz["utc"] <- tz["utc"] + 1
      else if (grepl("^[0-2][0-9]:[0-5][0-9]\\+03$", tm)) { tz["local"] <- tz["local"] + 1
        h <- (as.integer(substr(tm, 1, 2)) - 3) %% 24; out("utc", id, tm, sprintf("%02d:%sZ", h, substr(tm, 4, 5))) }
      else if (grepl("^[0-2][0-9]:[0-5][0-9]$", tm)) tz["unmarked"] <- tz["unmarked"] + 1
      else tz["U"] <- tz["U"] + 1
      facts[[id]] <- k3
    } else {
      refs <- if (length(p) >= 6 && startsWith(p[5], "ref=")) strsplit(sub("^ref=", "", p[5]), ",")[[1]] else character()
      joins[[id]] <- list(k3 = k3, refs = trimws(refs), letter = L)
    }
    if (length(why)) { bad <- bad + 1; out("bad", id, paste(why, collapse = ";")) }
  }
}
for (id in names(joins)) {
  j <- joins[[id]]; why <- character()
  if (length(j$refs) < 2) why <- c(why, "ref<2")
  if (length(unique(sub(":.*$", "", j$refs))) < 2) why <- c(why, "one letter")
  miss <- setdiff(j$refs, names(facts)); if (length(miss)) why <- c(why, paste0("missing:", paste(miss, collapse = "+")))
  want <- if (length(j$refs) && !length(miss) && all(unlist(facts[j$refs]) == "T")) "T" else "U"
  if (j$k3 != want) why <- c(why, paste0("k3 ", j$k3, "!=", want))
  if (length(why)) { bad <- bad + 1; out("bad", id, paste(why, collapse = ";")) }
}
per <- table(factor(sub(":.*$", "", names(facts)), levels = sub("\\.cells$", "", basename(files))))
out("facts", length(facts), paste(names(per)[per > 0], per[per > 0], sep = "=", collapse = ","))
out("times", paste(names(tz), tz, sep = "=", collapse = ","))
out("joins", length(joins)); out("bad", bad)
out("R", R.version.string)
out("verdict", if (bad == 0) "T" else "F")
quit(status = if (bad == 0) 0 else 1)
