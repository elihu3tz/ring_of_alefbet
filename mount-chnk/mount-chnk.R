# mount-chnk.R — mount on the owner's lines in mount-1223/mount.chnk (17:55, verbatim).
# Each line is printed as he wrote it; next to it, what the runner sees after the mount.
# Ports, tunnel, binding and execution: nothing is bound or executed here.
a <- commandArgs(trailingOnly = TRUE); els <- a[1]; src <- a[2]
L <- readLines(file.path(src, "mount.chnk"), warn = FALSE)
ex <- function(p) if (file.exists(p)) 0L else 125L
seen <- function(l) {
  f <- strsplit(l, "|", fixed = TRUE)[[1]]
  k <- f[2]
  if (k == "namespace") return(sprintf("ref_exit=%d", ex(file.path(els, "ns", "HEAD.ref"))))
  if (k == "entry") return(sprintf("file_exit=%d", ex(file.path(els, "entry", f[3]))))
  if (k == "MCP") return(sprintf("server.jl_exit=%d", ex(file.path(els, "mcp", "els-elihu3tz", "server.jl"))))
  if (k == "environment") return(sprintf("ACTIVE_ENV=%s", Sys.getenv("ACTIVE_ENV")))
  "NOT(executed)"
}
for (l in L) cat(sprintf("%s|mount:%s\n", l, seen(l)))
