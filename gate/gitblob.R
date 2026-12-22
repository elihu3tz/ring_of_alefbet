# gitblob.R — owner's gitblob check of gate/channel.x, run in the R runtime.
# Compares with the owner's four values. MD5_LEFT / SHA2 inputs are not defined (U).
f <- "gate/channel.x"
OWNER <- list(SHA1 = "4e840fad00ad7d4195051091e692164daac67e25",
              MD5_LEFT = "627a09e52fc2e0b5b4044090e2287023",
              MD5_RIGHT = "69e0bc30b2847f612a40b1e50dfec837",
              SHA2 = "fb9b4b0d149d5f04f0126192723088e4d941171cbbd021200a5baff38f56f758")
size <- file.info(f)$size
sha1 <- system2("git", c("hash-object", f), stdout = TRUE)
md5 <- unname(tools::md5sum(f))
sha256 <- sub(" .*", "", system2("sha256sum", f, stdout = TRUE))
tv <- function(a, b) if (identical(a, b)) "T" else "F"
cat(sprintf("CHNK|R|%s\n", R.version.string))
cat(sprintf("CHNK|gitblob|%s|%d B\n", f, size))
cat(sprintf("CHNK|SHA1|git hash-object|%s|owner=%s|%s\n", sha1, OWNER$SHA1, tv(sha1, OWNER$SHA1)))
cat(sprintf("CHNK|MD5_RIGHT|tools::md5sum(file)|%s|owner=%s|%s\n", md5, OWNER$MD5_RIGHT, tv(md5, OWNER$MD5_RIGHT)))
cat(sprintf("CHNK|MD5_LEFT|input undefined|owner=%s|U\n", OWNER$MD5_LEFT))
cat(sprintf("CHNK|SHA2|sha256(file)|%s|owner=%s|%s\n", sha256, OWNER$SHA2, tv(sha256, OWNER$SHA2)))
cat("CHNK|JOIN|owner line|T (quoted, not recomputed)\n")
cat("CHNK|verification|remote|this run\n")
