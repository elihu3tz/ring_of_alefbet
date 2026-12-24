# This notebook is running an R kernel. We will use system commands to install and run Lean 3 and Lean 4.
# Split out of issue #72, where it was pasted into the middle of Code.gs.

system("curl https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -sSf | sh -s -- -y", intern = TRUE)

# Add elan to PATH for subsequent system commands
sys_path <- Sys.getenv("PATH")
elan_path <- paste0(Sys.getenv("HOME"), "/.elan/bin")
Sys.setenv(PATH = paste(elan_path, sys_path, sep = ":"))

# Verify elan installation
system("elan --version", intern = TRUE)

# Lean 3 setup and run (Lean 3 lambda syntax: `fun h, ...`).
# ASCII `/\\` and `->` are used instead of the Unicode symbols, which R can mangle
# to "<U+2227>" when the session locale is not UTF-8.
system("elan toolchain install leanprover-community/lean:3.11.0", intern = TRUE)
writeLines("theorem my_lean3_theorem (p q : Prop) : p /\\ q -> p := fun h, h.left", "test3.lean")
# `elan run <toolchain> <command> <args>`: the `lean` command is required
system("elan run leanprover-community/lean:3.11.0 lean test3.lean", intern = TRUE)

# Lean 4 setup and run (Lean 4 lambda syntax: `fun h => ...`)
system("elan toolchain install leanprover/lean4:stable", intern = TRUE)
writeLines("theorem my_lean4_theorem (p q : Prop) : p /\\ q -> p := fun h => h.left", "test4.lean")
system("elan run leanprover/lean4:stable lean test4.lean", intern = TRUE)
