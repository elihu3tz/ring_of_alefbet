#!/usr/bin/env Rscript
# ==============================================================================
# ELS Reverse Runner (Rscript)
# Purpose : Reverse-order dry-run traversal of the IR pipeline
# (CHECK -> RUN -> PUSH -> ENV_SWITCH -> MOUNT) and the 9 release
# certificates from tag certificates-46961527988.
# Safety  : Non-destructive by default (execution = "NOT_EXECUTED").
# ==============================================================================
# Load existing manifest/bridge if present in the working directory
if (file.exists("els_certificates_manifest.R")) {
source("els_certificates_manifest.R")
}
# Fallback IR definition if els_runtime_bridge.R is not sourced
ir_steps_forward <- c("MOUNT", "ENV_SWITCH", "PUSH", "RUN", "CHECK")
ir_steps_reverse <- rev(ir_steps_forward)
run_reverse <- function(dry_run = TRUE) {
tryCatch({
cat("=== ELS Reverse Runner (Rscript) ===\n")
cat("Mode           : REVERSE (reverse order traversal)\n")
cat("Env Transition : .els -> ubuntu (reverse of ubuntu -> .els)\n")
cat("Execution      : NOT_EXECUTED\n")
cat("IR (forward)   :", paste(ir_steps_forward, collapse = " -> "), "\n")
cat("IR (reverse)   :", paste(ir_steps_reverse, collapse = " -> "), "\n\n")
if (exists("certificates_manifest", inherits = TRUE)) {
certs <- certificates_manifest
certs_rev <- certs[rev(seq_len(nrow(certs))), ]
reverse_only <- certs_rev[grepl("reverse$", certs_rev$name), ]
cat("--- Certificates (Reverse Order: all 9) ---\n")
print(certs_rev[, c("name", "bytes", "artifact_id", "sha256")], row.names = FALSE)
cat("\n--- Reverse-Lane Certificates Only ---\n")
print(reverse_only[, c("name", "bytes", "artifact_id", "sha256")], row.names = FALSE)
} else {
cat("Note: els_certificates_manifest.R not found in current directory; skipping manifest table.\n")
}
if (dry_run) {
cat("\nStatus         : DRY_RUN (no external mount or host mutation performed)\n")
}
invisible(TRUE)
}, error = function(e) {
message("Reverse runner error: ", conditionMessage(e))
invisible(FALSE)
})
}
if (sys.nframe() == 0L) {
run_reverse(dry_run = TRUE)
}
