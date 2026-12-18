f <- "/tmp/clipy/src/in.clipy"
d <- readBin(f, "raw", file.info(f)$size)
cat("MAGIC=", rawToChar(d[1:5]), " VERSION=", as.integer(d[6]), "\n", sep="")
hdr_sha <- paste(as.character(d[15:46]), collapse="")
z <- d[47:length(d)]
p <- memDecompress(z, type="gzip")
cat("PAYLOAD_BYTES=", length(p), "\n", sep="")
tf <- tempfile(); writeBin(p, tf)
psha <- sub(" .*", "", system2("sha256sum", tf, stdout=TRUE))
cat("PAYLOAD_SHA256=", psha, " HEADER_MATCH=", psha == hdr_sha, "\n", sep="")
n <- sum(as.integer(p[1:4]) * 256^(3:0))
js <- rawToChar(p[5:(4+n)])
m <- regmatches(js, gregexpr('\\{"name":"[^"]+","kind":"[^"]+","bytes":[0-9]+,"sha256":"[0-9a-f]+"\\}', js))[[1]]
off <- 4 + n; ok <- TRUE
for (e in m) {
  nm <- sub('.*"name":"([^"]+)".*', "\\1", e); b <- as.integer(sub('.*"bytes":([0-9]+).*', "\\1", e))
  sh <- sub('.*"sha256":"([0-9a-f]+)".*', "\\1", e)
  out <- file.path("extract", nm); dir.create("extract", showWarnings=FALSE)
  writeBin(p[(off+1):(off+b)], out); off <- off + b
  got <- sub(" .*", "", system2("sha256sum", out, stdout=TRUE))
  cat("CHNK|CLIPY|", nm, "|", b, "|", if (got == sh) "MATCH" else "MISMATCH", "\n", sep=""); ok <- ok && got == sh
}
cat("END_OFFSET=", off, " OF ", length(p), " INTEGRITY=", if (ok && off == length(p)) "MATCH" else "MISMATCH", "\n", sep="")
res <- system2("python3", c("-I", "extract/triggers.py"), stdout=TRUE, stderr=TRUE)
rc <- attr(res, "status"); if (is.null(rc)) rc <- 0
writeLines(res, "triggers.out.json")
cat("TRIGGERS_PY_EXIT=", rc, "\n", sep="")
vals <- as.integer(regmatches(paste(res, collapse=""), gregexpr('"value": [01]', paste(res, collapse="")))[[1]] |> sub(pattern='"value": ', replacement=''))
cat("OUTPUT=", paste(vals[1:9], collapse=","), " O9=", vals[10], " O10=", vals[11], "\n", sep="")
exp <- c(1,1,0,1,1,1,0,1,0)
cat("EXPECTED_MATCH=", identical(as.numeric(vals[1:9]), exp) && vals[10]==0 && vals[11]==1, " BITMASK=", sum(exp * 2^(0:8)), "\n", sep="")
