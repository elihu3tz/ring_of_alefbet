# mount.R — the same mount, read by R. Stations, entry regex and execution
# are read from mount.zig (owner's shape, 2026-12-23), not retyped here.
# Args: <els dir> <mount-1223 dir>. Prints CHNK lines; exit codes 0 / 125.
a <- commandArgs(trailingOnly = TRUE)
els <- if (length(a) >= 1) a[1] else ".els"
src <- if (length(a) >= 2) a[2] else "mount-1223"
z <- paste(readLines(file.path(src, "mount.zig"), warn = FALSE), collapse = "\n")
grab <- function(pat) regmatches(z, gregexpr(pat, z, perl = TRUE))[[1]]
st <- sub('.*\\.name = "([^"]+)".*', "\\1", grab('\\.name = "[^"]+"'))
re <- sub('.*\\.regex = "([^"]+)".*', "\\1", grab('\\.regex = "[^"]+"'))
re <- gsub("\\\\\\\\", "\\\\", re)
cat(sprintf("CHNK|owner|all|mount|R|%s\n", R.version.string))
dexit <- function(p) if (dir.exists(p)) 0L else 125L
for (i in seq_along(st)) {
  d <- file.path(els, "stations", st[i], ".git")
  cat(sprintf("CHNK|owner|all|mount|R_STATION|%d|elihu3tz/%s|target=.els|status=NOT(executed)|dir_exit=%d\n",
              i - 1L, st[i], dexit(d)))
}
nm <- if (file.exists(file.path(els, "names.txt"))) readLines(file.path(els, "names.txt")) else character()
hit <- nm[grepl(re, nm, perl = TRUE)]
for (h in hit) cat(sprintf("CHNK|owner|all|mount|R_ENTRY|elihu3tz/%s|regex=%s|dir_exit=%d\n",
                           h, re, dexit(file.path(els, "entry", h, ".git"))))
for (m in c("hush-lib", "huch-core"))
  cat(sprintf("CHNK|owner|all|mount|R_MISSING|%s|regex_exit=%d\n", m, if (grepl(re, m, perl = TRUE)) 0L else 125L))
for (t in c("user.std.in", "mnt.tar")) {
  f <- file.path(src, t)
  l <- tryCatch(untar(f, list = TRUE), error = function(e) character())
  out <- file.path(els, "mount", paste0("R.", t))
  rc <- tryCatch(untar(f, exdir = out), error = function(e) 125L)
  cat(sprintf("CHNK|owner|all|mount|R_TAR|%s|members=%d|untar_exit=%d\n", t, length(l), as.integer(rc)))
}
cat(sprintf("CHNK|owner|all|mount|R_ENTRY_MATCHED|%d\n", length(hit)))
