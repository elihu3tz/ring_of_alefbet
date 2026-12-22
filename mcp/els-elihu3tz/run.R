#!/usr/bin/env Rscript
# run.R — runs the Julia MCP server els-elihu3tz from the R runtime, over stdio (JSON-RPC 2.0),
# and prints what came back as CHNK lines. Base R only.
# usage: Rscript run.R <dir with server.jl> <out dir>
# The exit of this script is the exit of the Julia server (the exit is what is communicated).

a <- commandArgs(trailingOnly = TRUE)
dir <- if (length(a) >= 1) a[1] else "."
out <- if (length(a) >= 2) a[2] else "out"
dir.create(out, showWarnings = FALSE, recursive = TRUE)

chnk <- function(...) cat(paste(c("CHNK", "els-elihu3tz", "R", ...), collapse = "|"), "\n", sep = "")

cfg <- paste(readLines(file.path(dir, "els-elihu3tz.json"), warn = FALSE), collapse = "")
field <- function(k) {
  m <- regmatches(cfg, regexec(sprintf('"%s"[[:space:]]*:[[:space:]]*"([^"]*)"', k), cfg))[[1]]
  if (length(m) == 2) m[2] else NA_character_
}
uri <- field("resource_uri")
chnk("name", field("name"))
chnk("runtime", field("runtime"))
chnk("root", field("root"))
chnk("resource_uri", uri)
chnk("R", paste(R.version$major, R.version$minor, sep = "."))

shas <- sub(" .*$", "", grep("^[0-9a-f]{7,40} ", readLines(file.path(dir, "commits.txt"), warn = FALSE), value = TRUE))
chnk("commits", length(shas))

mnt <- readLines(file.path(dir, "mount.chnk"), warn = FALSE)
src <- sub("^CHNK\\|mount\\|source\\|", "", grep("^CHNK\\|mount\\|source\\|", mnt, value = TRUE))
art <- sub("^artifact:", "", src[1])
art_uri <- sprintf("%s/actions/artifacts/%s", sub("/actions/runs/.*$", "", uri), art)
chnk("mount", "source", src[1])
chnk("mount", "artifact_uri", art_uri)

julia <- Sys.which("julia")
if (!nzchar(julia)) {
  chnk("julia", "not found", "exit=127")
  quit(status = 127)
}

reqs <- c(
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"run.R","version":"0.1.0"}}}',
  '{"jsonrpc":"2.0","method":"notifications/initialized"}',
  '{"jsonrpc":"2.0","id":2,"method":"resources/list"}',
  sprintf('{"jsonrpc":"2.0","id":3,"method":"resources/read","params":{"uri":"%s"}}', uri),
  '{"jsonrpc":"2.0","id":4,"method":"tools/list"}',
  '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"read_run","arguments":{}}}',
  sprintf('{"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"read_commit","arguments":{"sha":"%s"}}}', shas[1]),
  sprintf('{"jsonrpc":"2.0","id":7,"method":"tools/call","params":{"name":"read_commit","arguments":{"sha":"%s"}}}', shas[length(shas)]),
  sprintf('{"jsonrpc":"2.0","id":8,"method":"resources/read","params":{"uri":"%s"}}', art_uri),
  '{"jsonrpc":"2.0","id":9,"method":"tools/call","params":{"name":"mount_status","arguments":{}}}'
)
names_ <- c("1" = "initialize", "2" = "resources/list", "3" = "resources/read", "4" = "tools/list",
            "5" = "tools/call read_run", "6" = paste("tools/call read_commit", shas[1]),
            "7" = paste("tools/call read_commit", shas[length(shas)]),
            "8" = paste("resources/read artifact", art), "9" = "tools/call mount_status")
writeLines(reqs, file.path(out, "mcp.requests.jsonl"))

res <- suppressWarnings(system2(julia, c("--startup-file=no", shQuote(file.path(dir, "server.jl"))),
                                input = reqs, stdout = TRUE, stderr = file.path(out, "server.stderr")))
st <- attr(res, "status")
st <- if (is.null(st)) 0L else as.integer(st)
writeLines(res, file.path(out, "mcp.responses.jsonl"))
for (l in readLines(file.path(out, "server.stderr"), warn = FALSE)) cat(l, "\n", sep = "")

unesc <- function(x) gsub('\\"', '"', x, fixed = TRUE)
grab <- function(x, k) {
  m <- regmatches(x, regexec(sprintf('"%s":[[:space:]]*"([^"]*)"', k), x))[[1]]
  if (length(m) == 2) m[2] else "none"
}
for (i in names(names_)) {
  l <- grep(sprintf('^\\{"jsonrpc":"2.0","id":%s,', i), res, value = TRUE)
  kind <- if (length(l) == 0) "no answer" else if (grepl('^\\{"jsonrpc":"2.0","id":[0-9]+,"result":', l[1])) "result" else "error"
  extra <- character(0)
  if (length(l) > 0) {
    if (i == "1") extra <- c(paste0("protocolVersion=", grab(l[1], "protocolVersion")))
    if (i == "2") extra <- c(paste0("resources=", lengths(regmatches(l[1], gregexpr('"uri":', l[1])))))
    if (i == "4") extra <- c(paste0("tools=", lengths(regmatches(l[1], gregexpr('"inputSchema":', l[1])))))
    if (i %in% c("3", "5")) {
      u <- unesc(l[1])
      extra <- c(paste0("http=", sub('.*"http_status":([0-9]+).*', "\\1", l[1])),
                 paste0("run=", grab(u, "name")), paste0("head_branch=", grab(u, "head_branch")),
                 paste0("head_sha=", grab(u, "head_sha")), paste0("conclusion=", grab(u, "conclusion")))
    }
    if (i %in% c("6", "7")) {
      u <- unesc(l[1])
      extra <- c(paste0("http=", sub('.*"http_status":([0-9]+).*', "\\1", l[1])), paste0("sha=", grab(u, "sha")))
    }
    if (i == "8") {
      u <- unesc(l[1])
      extra <- c(paste0("http=", sub('.*"http_status":([0-9]+).*', "\\1", l[1])), paste0("name=", grab(u, "name")),
                 paste0("expired=", sub('.*"expired":[[:space:]]*(true|false).*', "\\1", u)),
                 paste0("digest=", grab(u, "digest")))
    }
    if (i == "9") {
      txt <- grab(l[1], "text")
      for (m in strsplit(txt, "\\n", fixed = TRUE)[[1]]) cat(m, "\n", sep = "")
    }
    if (kind == "error") extra <- c(extra, paste0("message=", grab(l[1], "message")))
  }
  do.call(chnk, as.list(c(names_[[i]], kind, extra)))
}
chnk("server", paste0("exit=", st))
quit(status = st)
