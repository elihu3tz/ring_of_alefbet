#!/bin/tcsh -f
set channel = ( \
    'CHNK|env|channel runtime|Claude in cloud container|fixed|T' \
    'CHNK|env|root=elihu3tz in channel|cannot be set|F' \
    'CHNK|env|els in channel|cannot be set|F' \
)
set ref = "4d01735"
# Git plumbing — read-only
# Filter Claude trailers from commit message.
# Preserve author metadata and existing commit history.
git cat-file commit "$ref" | \
perl -0777 -pe '\
    s/\A.*?\r?\n\r?\n//s;\
    s/^Co-Authored-By:[ \t]*Claude[^\r\n]*(?:\r?\n|\z)//gmi;\
    s/^Claude-Session:[^\r\n]*(?:\r?\n|\z)//gmi;\
'
# OpenAI/OpenAI-Session trailers are not inserted.
# No commit, amend, or force-push.
# Execution: NOT_EXECUTED
