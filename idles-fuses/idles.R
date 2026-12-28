# idles.R: the 27 idles on their fuses, in the R runtime alone (base R and git; no Python, no jax).
# namespace: elihu3tz/* | envelope: ymlc.pack | environment: .els | runtime: R
# Runs inside the envelope (shell: bash idles-fuses/ymlc.sh). exit: 0 every pair equal, 125 a pair differs.
invisible(Sys.setlocale("LC_ALL", "C.UTF-8"))
if (!exists(".els", inherits = FALSE)) .els <- new.env()
local({
  root <- Sys.getenv("ROOT"); namespace <- Sys.getenv("NAMESPACE"); environment <- Sys.getenv("ENV"); runtime <- "R"
}, envir = .els)
chnk <- function(...) cat("CHNK|", paste(..., sep = "|"), "\n", sep = "")
pair <- function(a, b) paste0(substr(a, 1, 8), if (identical(a, b)) "==" else "!=", substr(b, 1, 8))
chnk("R", as.character(getRversion()), paste0("root=", .els$root), paste0("env=", .els$environment), paste0("runtime=", .els$runtime))

# One row per fuse, from githistory.gitblob: idle, blob, commit:path.
l <- readLines(Sys.getenv("GITHISTORY"), encoding = "UTF-8")
l <- grep("^# commute gitignore=", l, value = TRUE)
rx <- "^# commute gitignore=(.*)\\|idle ([^|]+)\\|blob ([0-9a-f]{40}) [^0-9a-f]+([0-9a-f]{40}):(.*)$"
stopifnot(length(l) > 0, grepl(rx, l))
f <- data.frame(idle = sub(rx, "\\2", l), blob = sub(rx, "\\3", l), commit = sub(rx, "\\4", l), at = sub(rx, "\\5", l))

# Each blob twice: from the envelope (ymlc.pack) and from the namespace on GitHub, at the commit of githistory.gitblob.
u <- f[!duplicated(f$blob), ]
env <- file.path("blobs", u$blob); git <- file.path(tempdir(), u$blob)
url <- paste0("https://raw.githubusercontent.com/elihu3tz/ring_of_alefbet/", u$commit, "/",
              vapply(strsplit(u$at, "/", fixed = TRUE), function(p) paste(vapply(p, URLencode, "", reserved = TRUE), collapse = "/"), ""))
for (i in seq_along(url)) download.file(url[i], git[i], quiet = TRUE, mode = "wb")
each <- function(p, run) vapply(p, function(x) if (file.exists(x)) run(x) else "none", "", USE.NAMES = FALSE)
sha1 <- function(p) each(p, function(x) system2("git", c("hash-object", "--no-filters", x), stdout = TRUE))
sha2 <- function(p) each(p, function(x) substr(system2("sha256sum", x, stdout = TRUE), 1, 64))
md5 <- function(p) each(p, function(x) unname(tools::md5sum(x)))
s1 <- sha1(env); m <- list(md5(env), md5(git)); s2 <- list(sha2(env), sha2(git))
same <- s1 == u$blob & m[[1]] == m[[2]] & s2[[1]] == s2[[2]]
for (i in rev(seq_along(url))) chnk("blob", i, paste0("sha1|", pair(s1[i], u$blob[i])), paste0("md5|", pair(m[[1]][i], m[[2]][i])), paste0("sha2|", pair(s2[[1]][i], s2[[2]][i])))

# The idles, and the ring: arc i joins fuse i and the next one, the last joins the first.
eq <- function(a, b) paste0(a, if (a == b) "==" else "!=", b)
f$ok <- same[match(f$blob, u$blob)]
for (s in unique(f$idle)) { k <- f$idle == s; chnk("idle", s, eq(sum(f$ok[k]), sum(k))) }
n <- nrow(f); arc <- f$ok & f$ok[c(seq_len(n)[-1], 1L)]
chnk("ring", paste0("arcs|", eq(sum(arc), n)))
rc <- if (all(arc)) 0L else 125L
chnk("idles", paste0("runtime=R|idles=", length(unique(f$idle))), paste0("fuses|", eq(sum(f$ok), n)), paste0("exit=", rc))
quit(status = rc)
