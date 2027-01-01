# mount-status.R: mount on the owner's lines in mount-status/mount.chnk (Dec 26 11:26, verbatim).
# Each line is printed as he wrote it; next to it, what the runner sees after the mount.
# Tunnel, runtime, execution and reset stay as he wrote them: nothing is bound or reset here.
a <- commandArgs(trailingOnly = TRUE); els <- a[1]; src <- a[2]
L <- readLines(file.path(src, "mount.chnk"), warn = FALSE)
ex <- function(p) if (file.exists(p)) 0L else 125L
sums <- readLines(file.path(els, "sha256.txt"), warn = FALSE)
hashes <- sub(" .*", "", sums)
seen <- function(l) {
  f <- strsplit(l, "|", fixed = TRUE)[[1]]
  k <- f[3]; v <- if (length(f) >= 4) f[4] else ""
  if (k == "SOURCE") return(sprintf("els_dir_exit=%d", ex(els)))
  if (k == "UTC") return(sprintf("run_utc=%s", format(Sys.time(), "%Y-%m-%dT%H:%M:%SZ", tz = "UTC")))
  if (k == "mcp_server") return(sprintf("server.jl_exit=%d", ex(file.path(els, "mcp", "els-elihu3tz", "server.jl"))))
  if (k == "observed_pwd") return(sprintf("pwd=%s", getwd()))
  if (k == "observed_environment") return(sprintf("ACTIVE_ENV=%s", Sys.getenv("ACTIVE_ENV")))
  if (k == "marshal_sha256") return(sprintf("mounted_files=%d|same_sha256=%s", length(hashes),
                                            if (tolower(v) %in% hashes) "T" else "F"))
  "NOT(executed)"
}
for (l in L) cat(sprintf("%s|mount:%s\n", l, seen(l)))
