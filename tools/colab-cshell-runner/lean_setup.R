# Lean 3 / Lean 4 ELS receipt check, run from R (for example an R kernel in Colab).
# Split out of issue #72. It runs the same check as the "ELS Lean 3 and 4 receipt" workflow
# (elihu3tz/ring-of-ma, .github/workflows/els-lean.yml):
#   - the same pinned versions (Lean 3.51.1, Lean 4.33.1)
#   - the same Certificate.lean built from els/lean-receipt.json
# If Lean 3 cannot be installed here, it uses the workflow's latest successful Lean 3 run
# and checks that its Certificate.lean matches the one generated here byte for byte.
#
# Settings (environment variables):
#   ELS_RECEIPT   path to lean-receipt.json        (default: els/lean-receipt.json)
#   ELS_REPO      repo that runs els-lean.yml      (default: elihu3tz/ring-of-ma)
#   GITHUB_TOKEN  needed for the CI fallback when the gh CLI is not available

LEAN3 <- "leanprover-community/lean:3.51.1"
LEAN4 <- "leanprover/lean4:v4.33.1"
receipt_path <- Sys.getenv("ELS_RECEIPT", "els/lean-receipt.json")
els_repo <- Sys.getenv("ELS_REPO", "elihu3tz/ring-of-ma")

# Run a shell command, print its output, and stop on a non-zero exit status.
# (system(intern = TRUE) on its own only raises a warning, so failures went unnoticed.)
run <- function(cmd, must = TRUE) {
  out <- suppressWarnings(system(paste(cmd, "2>&1"), intern = TRUE))
  if (length(out)) writeLines(out)
  st <- attr(out, "status")
  st <- if (is.null(st)) 0L else st
  if (must && st != 0) stop(sprintf("command failed (status %d): %s", st, cmd), call. = FALSE)
  invisible(list(out = out, status = st))
}

# ---- elan ----------------------------------------------------------------
elan_bin <- file.path(Sys.getenv("HOME"), ".elan", "bin")
Sys.setenv(PATH = paste(elan_bin, Sys.getenv("PATH"), sep = ":"))
if (Sys.which("elan") == "") {
  run("curl -sSf https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none")
}
run("elan --version")

# ---- receipt -> certificate (same rules as els-lean.yml) ------------------
receipt_text <- paste(readLines(receipt_path, warn = FALSE), collapse = "\n")
if (requireNamespace("jsonlite", quietly = TRUE)) {
  r <- jsonlite::fromJSON(receipt_text, simplifyVector = FALSE)
  verified <- vapply(r$files, function(x) isTRUE(x$verified_local), logical(1))
  success <- vapply(r$lanes, function(x) isTRUE(x$success), logical(1))
  payload_exec <- isTRUE(r$payload_execution)
} else {
  # Base-R fallback: the receipt has one "verified_local" per file and one "success" per lane.
  grab <- function(key) {
    m <- regmatches(receipt_text, gregexpr(sprintf('"%s"\\s*:\\s*(true|false)', key), receipt_text))[[1]]
    grepl("true$", m)
  }
  verified <- grab("verified_local")
  success <- grab("success")
  payload_exec <- any(grab("payload_execution"))
}
stopifnot(length(verified) == 4, length(success) == 8, !payload_exec)
mask <- function(bits) sum(2^(which(bits) - 1))
f_mask <- mask(verified)
l_mask <- mask(success)
cat(sprintf("receipt: %s  file_mask=%d  lane_mask=%d\n", receipt_path, f_mask, l_mask))

certificate <- function(n, proof) {
  paste0(
    "-- Finite receipt verification only; no opaque payload executed.\n",
    sprintf("example : (%d : %s) = 15 := %s\n", f_mask, n, proof),
    sprintf("example : (%d : %s) = 255 := %s\n", l_mask, n, proof),
    sprintf("example : (%d : %s) = 4 := %s\n", length(verified), n, proof),
    sprintf("example : (%d : %s) = 8 := %s\n", length(success), n, proof)
  )
}
write_exact <- function(text, path) {
  con <- file(path, "wb"); on.exit(close(con))
  writeBin(charToRaw(text), con)
}
write_exact(certificate("nat", "dec_trivial"), "Certificate3.lean")
write_exact(certificate("Nat", "by decide"), "Certificate4.lean")

# Toolchain smoke tests (ASCII /\ and -> : R can mangle Unicode in a non-UTF-8 locale).
writeLines("theorem my_lean3_theorem (p q : Prop) : p /\\ q -> p := fun h, h.left", "test3.lean")
writeLines("theorem my_lean4_theorem (p q : Prop) : p /\\ q -> p := fun h => h.left", "test4.lean")

# ---- Lean 4 (local) --------------------------------------------------------
run(sprintf("elan toolchain install %s", LEAN4))
run(sprintf("elan run %s lean --version", LEAN4))
run(sprintf("elan run %s lean test4.lean", LEAN4))
run(sprintf("elan run %s lean Certificate4.lean", LEAN4))
cat("LEAN4=local\n")

# ---- Lean 3: local, else the current els-lean.yml run ---------------------------
gh_api <- function(path, out = NULL) {
  dest <- if (is.null(out)) "" else sprintf(" > '%s'", out)
  if (Sys.which("gh") != "") {
    cmd <- sprintf("gh api '%s'%s", path, dest)
  } else {
    token <- Sys.getenv("GITHUB_TOKEN")
    if (token == "") stop("CI fallback needs the gh CLI or GITHUB_TOKEN", call. = FALSE)
    cmd <- sprintf("curl -sSfL -H 'Authorization: Bearer %s' -H 'Accept: application/vnd.github+json' 'https://api.github.com/%s'%s",
                   token, path, dest)
  }
  res <- suppressWarnings(system(cmd, intern = is.null(out)))
  if (is.null(out)) {
    st <- attr(res, "status")
    if (!is.null(st) && st != 0) stop("GitHub API call failed: ", path, call. = FALSE)
    paste(res, collapse = "\n")
  } else if (res != 0) stop("GitHub download failed: ", path, call. = FALSE)
}
json_field <- function(text, key) {
  m <- regmatches(text, regexpr(sprintf('"%s"\\s*:\\s*("[^"]*"|[0-9]+)', key), text))
  if (!length(m)) return(NA_character_)
  gsub('^"|"$', "", sub('^"[^"]*"\\s*:\\s*', "", m))
}

lean3 <- "FAIL"
local3 <- run(sprintf("elan toolchain install %s", LEAN3), must = FALSE)
if (local3$status == 0) {
  run(sprintf("elan run %s lean test3.lean", LEAN3))
  run(sprintf("elan run %s lean Certificate3.lean", LEAN3))
  lean3 <- "local"
} else {
  cat("Lean 3 not installable here; using the current els-lean.yml run of", els_repo, "\n")
  runs <- gh_api(sprintf("repos/%s/actions/workflows/els-lean.yml/runs?status=success&per_page=1", els_repo))
  run_id <- json_field(runs, "id")
  if (is.na(run_id)) stop("no successful els-lean.yml run found", call. = FALSE)
  jobs <- gh_api(sprintf("repos/%s/actions/runs/%s/jobs", els_repo, run_id))
  # One block per job (steps don't start with {"id"); a job's own "conclusion" comes
  # before its "steps", so the first "conclusion" in the block is the job's.
  blocks <- strsplit(jobs, '\\{"id"')[[1]]
  job3 <- blocks[grepl('"name"\\s*:\\s*"verify \\(3\\)"', blocks)]
  concl3 <- if (length(job3)) json_field(job3[1], "conclusion") else NA
  cat(sprintf("run %s  verify (3): %s\n", run_id, concl3))
  arts <- gh_api(sprintf("repos/%s/actions/runs/%s/artifacts", els_repo, run_id))
  blocks <- strsplit(arts, '\\{"id"')[[1]]
  b3 <- blocks[grepl('"name"\\s*:\\s*"els-lean-3"', blocks)]
  art_id <- if (length(b3)) sub("^\\s*:\\s*([0-9]+).*", "\\1", b3[1]) else NA
  if (is.na(art_id) || !grepl("^[0-9]+$", art_id)) stop("artifact els-lean-3 not found in run ", run_id, call. = FALSE)
  dir.create("ci3", showWarnings = FALSE)
  gh_api(sprintf("repos/%s/actions/artifacts/%s/zip", els_repo, art_id), out = "ci3/els-lean-3.zip")
  utils::unzip("ci3/els-lean-3.zip", exdir = "ci3")
  same <- identical(readBin("ci3/Certificate.lean", "raw", 1e6), readBin("Certificate3.lean", "raw", 1e6))
  cat(sprintf("CI Certificate.lean %s local Certificate3.lean\n", if (same) "==" else "!="))
  if (identical(concl3, "success") && same) lean3 <- paste0("ci:", run_id)
}
cat(sprintf("LEAN3=%s\n", lean3))
if (lean3 == "FAIL") {
  if (interactive()) stop("Lean 3 check failed", call. = FALSE) else quit(status = 1)
}
cat("ELS_RECEIPT=T; PAYLOAD_EXEC=F\n")
