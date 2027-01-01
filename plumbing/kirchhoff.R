# kirchhoff.R <netlist.cir> <ngspice output> <target mA>: solves the same netlist independently by nodal analysis
# (a conducting fet = its on-resistance 1/(kp*(vgs-vto))), checks the current law at every mos and the voltage law on the ring, and compares with ngspice.
a <- commandArgs(TRUE); tol <- 1e-9; near <- 1e-7   # near: how far from the target the current may be
target <- as.numeric(a[3]) / 1000
line <- function(...) cat(paste("CHNK", ..., sep = "|"), "\n", sep = "")
x <- readLines(a[1]); env <- sub(".*environment=([a-z]+).*", "\\1", x[1])
par <- grep("^\\.param", x, value = TRUE); g <- function(n) as.numeric(sub(paste0(".*", n, "=([-0-9.e]+).*"), "\\1", par))
vbit <- g("vbit"); rbit <- g("rbit"); ron <- 1 / (as.numeric(sub(".*kp=([0-9.]+).*", "\\1", grep("^\\.model fet", x, value = TRUE))) * 4); n <- sum(grepl("^\\* arc", x))
tok <- strsplit(grep("^VG", x, value = TRUE), " "); on <- vapply(tok, function(t) as.numeric(t[5]) > 1, TRUE); names(on) <- vapply(tok, `[`, "", 1)
G <- vapply(0:(n - 1), function(k) sum(vapply(c("p", "q"), function(b) if (on[[paste0("VG", b, k, 1)]] && on[[paste0("VG", b, k, 2)]]) 1 / (2 * (rbit + ron)) else 0, 0)), 0)
# unknown: voltages of m1..m(n-1); m0 = n*vbit, the closing node = 0. gmin keeps an open ring solvable, as in SPICE.
gmin <- 1e-15   # at 1e-12 the leak itself passed tol from 66 mos on (it grows as n^2)
M <- diag(gmin, n - 1); rhs <- numeric(n - 1); V0 <- n * vbit
for (k in 0:(n - 1)) { i <- k; j <- if (k == n - 1) NA else k + 1
  if (i > 0) M[i, i] <- M[i, i] + G[k + 1]; if (!is.na(j)) M[j, j] <- M[j, j] + G[k + 1]
  if (i > 0 && !is.na(j)) { M[i, j] <- M[i, j] - G[k + 1]; M[j, i] <- M[j, i] - G[k + 1] }
  if (i == 0 && !is.na(j)) rhs[j] <- rhs[j] + G[k + 1] * V0 }
v <- c(V0, solve(M, rhs, tol = 1e-30), 0); I <- G * -diff(v)
s <- if (file.exists(a[2])) grep("#branch *=", readLines(a[2]), value = TRUE) else character()
val <- as.numeric(sub(".*= *", "", s)); names(val) <- trimws(sub("#branch.*", "", s))
if (length(val) != 2 * n + 1) { line("cir", env, "ngspice", paste0("vectors=", length(val), "/", 2 * n + 1), "exit=2"); quit(status = 2) }
ip <- val[paste0("vp", 0:(n - 1))]; iq <- val[paste0("vq", 0:(n - 1))]; arc <- ip + iq
kcl <- max(abs(arc - c(arc[-1], arc[1])), abs(-val[["vring"]] - arc[1])); kvl <- abs(sum(-diff(v)) - V0)
mA <- function(z) sprintf("%.6f", 1000 * z + 0)
line("cir", env, "input", sprintf("ln2=%.6f V per arc|R=%.3f ohm|fets_on=%d/%d", vbit, rbit, sum(on), length(on)))
line("cir", env, "pi", paste0("I=", mA(ip[1]), "mA"), "2pi", paste0("I=", mA(iq[1]), "mA"), "parallel sum", paste0("I=", mA(arc[1]), "mA"))
line("cir", env, "between two mos", paste0("arcs=", n), paste0("min=", mA(min(arc)), "mA"), paste0("max=", mA(max(arc)), "mA"))
line("cir", env, "Kirchhoff", sprintf("current_law_residue=%.1e A|voltage_law_residue=%.1e V", kcl, kvl), if (kcl < tol && kvl < tol) "==" else "!=")
same <- max(abs(arc - I)); line("cir", env, "ngspice==R", sprintf("max_difference=%.1e A", same), if (same < tol) "==" else "!=")
hit <- max(abs(arc - target)) < near
line("cir", env, "current", paste0("solved=", mA(mean(arc)), "mA"), paste0("target=", a[3], "mA"), if (hit) "==" else "!=")
quit(status = if (hit && same < tol && kcl < tol) 0 else 125)
