# R RUNTIME | namespace elihu3tz | root @elihu3tz | author @elihu3tz
# ymlc.pack wraps every declaration. External binding remains U.
if (!exists(".els", inherits = FALSE)) {
    .els <- new.env(parent = baseenv())
}
stopifnot(is.environment(.els))

local({
    root      <- "@elihu3tz"
    author    <- "@elihu3tz"
    namespace <- "elihu3tz"
    pack      <- "ymlc.pack"

    declarations <- list(
        runtime = "R",
        environment = ".els",
        uuid.version = "5",
        uuid.namespace = "URL",
        namespace.URI = "https://github.com/elihu3tz",
        namespace.uuid = "7d56035f-9182-527a-b3ae-f3d6926b499e",
        namespace.github_id = "193601986",
        namespace.node = "U_kgDOC4ohwg",
        repo = "elihu3tz/pardes",
        repo.URI = "https://github.com/elihu3tz/pardes",
        repo.uuid = "2ebad53a-466b-5413-912d-00573e9429af",
        repo.github_id = "1497699861",
        repo.node = "R_kgDOWUUWFQ",
        file.runtime.ymlc.local.URI = "file:///home/user/pardes/jl/R/runtime.ymlc",
        file.runtime.ymlc.local.uuid = "5244f928-2f7d-5208-bcf6-21c653a7e106",
        file.runtime.ymlc.local.blob = "8631d7a7c329522b71fc6acbd13f7c181d223131",
        file.runtime.ymlc.local.transfer_uuid = "829c8cea-e65c-4c2a-b349-403d4f7cec25",
        file.runtime.ymlc.github.URI = "https://github.com/elihu3tz/pardes/blob/claude/festive-sagan-i8wto7/jl/R/runtime.ymlc",
        file.runtime.ymlc.github.uuid = "2de0d861-3eb9-52ee-86b0-4a36f2a3dba2",
        file.runtime.ymlc.github.blob = "8631d7a7c329522b71fc6acbd13f7c181d223131",
        file.yashir_marshal.ymlc.local.URI = "file:///home/user/pardes/jl/R/yashir_marshal.ymlc",
        file.yashir_marshal.ymlc.local.uuid = "33705c93-0b02-5f98-9ecd-c857c204db15",
        file.yashir_marshal.ymlc.local.blob = "012f190c99e54106c7e1903b369f64dc928b7802",
        file.yashir_marshal.ymlc.github.URI = "https://github.com/elihu3tz/pardes/blob/claude/festive-sagan-i8wto7/jl/R/yashir_marshal.ymlc",
        file.yashir_marshal.ymlc.github.uuid = "f4e01ded-310e-55be-a572-26dad3856e08",
        file.yashir_marshal.ymlc.github.blob = "012f190c99e54106c7e1903b369f64dc928b7802",
        folder.local = "jl/R/",
        folder.local.URI = "file:///home/user/pardes/jl/R/",
        folder.local.uuid = "d515c31f-2f29-5032-8cdc-c3cc9ec9934c",
        folder.local.inode = "1097739",
        folder.local.tree = "2dac6140d96878ec79270ad42ac48b5f99c882f5",
        folder.github = "jl/R/",
        folder.github.URI = "https://github.com/elihu3tz/pardes/tree/claude/festive-sagan-i8wto7/jl/R",
        folder.github.uuid = "f56fc33f-be80-5d81-aa6c-9e9dc2594333",
        folder.github.tree = "87b8c04ad2e9a5c79ebb18115ea2804de39601f3",
        folder.uploads = "uploads",
        folder.uploads.URI = "file:///root/.claude/uploads/d8555fe1-6e72-5578-b31a-6910c9d69fb4/",
        folder.uploads.uuid = "d8555fe1-6e72-5578-b31a-6910c9d69fb4",
        git.branch = "claude/festive-sagan-i8wto7",
        git.local_head = "ccff82b",
        git.remote_head = "4f4507f",
        git.tree_equal = "F",
        git.pull = "NOT(executed)",
        report.source = "user_declared",
        report.external_verification = "NOT(executed)",
        report.repository_update = "NOT(executed)"
    )

    ymlc.pack <- list(
        format = "ymlc.pack",
        namespace = namespace,
        root = root,
        author = author,
        runtime = "R",
        declarations = declarations
    )

    CHNK <- c(
        paste0("CHNK|pack|", ymlc.pack$format),
        paste0("CHNK|namespace|", ymlc.pack$namespace),
        paste0("CHNK|root|", ymlc.pack$root),
        paste0("CHNK|author|", ymlc.pack$author),
        paste0("CHNK|runtime|", ymlc.pack$runtime),
        paste0("CHNK|decl|", names(ymlc.pack$declarations), "=",
               unlist(ymlc.pack$declarations, use.names = FALSE)),
        paste0("CHNK|runtime|R|", R.version.string, "|executed|T")
    )

    cat(CHNK, sep = "\n")
}, envir = .els)
