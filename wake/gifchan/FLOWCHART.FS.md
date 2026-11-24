# FLOWCHART.FS · GIF channel

CHNK|ל|gifchan|return|[EXPORT] FORMAT=GIF REGISTER=10 MODE=OPAQUE RAW_MUTATION=F AUTO_APPROVAL=F; every edge measured

```mermaid
flowchart LR
    SRC["wake/ssem.gift<br/>GIFT · 4880 B<br/>sha256 a9ae8018…"]
    GIF["wake/gifchan/channel.gif<br/>GIF89a 8×8 · 5209 B<br/>frame 8C5F00FF00570000<br/>ink BEBBDE"]
    APP["Application Extension<br/>RINGOPAQ1.0<br/>payload, skipped by decoders"]
    COM["Comment Extension<br/>EXPORT lines + PAYLOAD_SHA256"]
    VIEW["Chromium decode<br/>pixels 8C5F00FF00570000<br/>payload not shown"]
    BLOB["git blob 362678d<br/>branch ל @ 0c4c7c5"]
    REST["REST GET contents<br/>HTTP 200 · base64"]
    RAW["REST GET raw media type"]
    OUT["decoded payload<br/>4880 B · sha256 a9ae8018…"]
    SRC -->|"enc · copy, no change"| APP
    SRC -->|"sha256"| COM
    APP --> GIF
    COM --> GIF
    GIF -->|"T"| VIEW
    GIF -->|"push, own branch only"| BLOB
    BLOB -->|"T byte-identical"| REST
    BLOB -->|"T byte-identical"| RAW
    REST -->|"dec"| OUT
    OUT -->|"T = SRC, RAW_MUTATION F"| SRC
```

| edge | result |
|---|---|
| ssem.gift → channel.gif → decode, local | T, byte-identical |
| channel.gif in Chromium | T, 8×8, pixels = frame 8C5F00FF00570000, ink 190,187,222 |
| push to branch ל, then REST contents (HTTP 200) | T, GIF byte-identical, payload byte-identical to ssem.gift |
| REST raw media type | T, GIF byte-identical |
| ssem.gift itself via REST (FORMAT = GIFT) | T, byte-identical |
| AUTO_APPROVAL | F: no PR, no merge, no workflow; push to ל's own branch only |
| REGISTER = 10 | carried as written in the comment extension; not given a meaning here |
