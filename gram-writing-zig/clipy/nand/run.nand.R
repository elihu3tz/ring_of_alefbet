res <- system2("python3", c("-I", "triggers.nand.py"), stdout=TRUE, stderr=TRUE)
rc <- attr(res, "status"); if (is.null(rc)) rc <- 0
writeLines(res, "triggers.nand.out.txt"); cat(tail(res, 6), sep="\n"); cat("TRIGGERS_NAND_EXIT=", rc, "\n", sep="")
nand <- function(...) as.integer(!all(c(...) == 1))
o <- c(1,1,0,1,1,1,0,1,0)
g <- c(nand(o[1:3]), nand(o[4:6]), nand(o[7:9]))
o9 <- nand(g); o10 <- 1 - o9; o11 <- 1 - o10
cat("NETLIST_LOGIC|G=", paste(g, collapse=","), "|O9=", o9, "|O10=", o10, "|O11=", o11, "\n", sep="")
cat("NAND9_DIRECT|O9=", nand(o), "\n", sep="")
