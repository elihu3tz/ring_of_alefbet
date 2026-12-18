# ============================================================
# SCH-K3 / R.RUNTIME / .NET / JL
# IDENT = 8
# DIRECTION = REVERSE
# RECURSION = TAIL
# ============================================================

FRAME <- list(

  runtime = "R",

  dotnet = r"(
using System;
using System.Collections.Generic;

public static class RootFrame
{
    public const int IDENT = 8;

    public static List<string> Tail(
        string[] src,
        int index,
        List<string> acc
    )
    {
        if (index < 0)
            return acc;

        acc.Add(src[index]);

        return Tail(src, index - 1, acc);
    }
}
)",

  jl = r"(
module SCH_ROOT

const IDENT = 8

const FILE = "appsscript.json"

const LIBRARY_ID =
    "libfile_fde3_f-f94330a8c7e081919281437a21e2283f_f3fd0279ebb88191b30ae5aeb31e2283f_f3fd0279ebb88191b30ae5aeb"

const OWNER_VERSION = "0"

const SRC = [

    "setxattr:user.library-file-id",
    "setxattr:user.library-file-version",
    "assert:user.library-file-id",
    "assert:user.library-file-version"

]

function tail(src, i=length(src), acc=String[])

    i == 0 && return acc

    push!(acc, src[i])

    return tail(src, i - 1, acc)

end

const REVERSE = tail(SRC)

const ROOT = (
    ident = IDENT,
    direction = :REVERSE,
    recursion = :TAIL,
    file = FILE,
    operations = REVERSE,
    execution = :NOT_RUN
)

end
)",

  python = r"(
import os

p = 'appsscript.json'

ident = 8

library_id = (
    b'libfile_fde3_f-f94330a8c7e081919281437a21e2283f_f3fd0279ebb88191b30ae5c1a5353d2'
)

version = b'0'

# Reverse representation; not execution order.

SRC = [
    (
        "assert",
        "user.library-file-version",
        version
    ),
    (
        "assert",
        "user.library-file-id",
        library_id
    ),
    (
        "setxattr",
        "user.library-file-version",
        version
    ),
    (
        "setxattr",
        "user.library-file-id",
        library_id
    )
]
)",

  execution = "NOT_RUN",

  tail = r"({
  "timeZone": "Asia/Jerusalem",
  "dependencies": {},
  "exceptionLogging": "STACKDRIVER",
  "runtimeVersion": "V8",
  "oauthScopes": [
    "https://www.googleapis.com/auth/script.scriptapp"
  ]
})"

)
