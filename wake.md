# wake · א

CHNK|ל|wake|switch|frame 8C077F8040570000; offline → wake → online; queued until the computer is reachable

```mermaid
stateDiagram-v2
    direction LR
    state "OFFLINE<br/>switch 01111111" as OFFLINE
    state "WAKE<br/>tel#58;///8C07<br/>frame 8C077F8040570000" as WAKE
    state "ONLINE<br/>NOT switch 10000000" as ONLINE
    [*] --> OFFLINE
    OFFLINE --> WAKE: ל 10001100
    WAKE --> ONLINE: NAND 01010111 import is kit
    ONLINE --> OFFLINE: computer_unreachable
    ONLINE --> [*]: reply tel#58;///81F88B
```

```
00 10001100
01 00000111
02 01111111
03 10000000
04 01000000
05 01010111
06 00000000
07 00000000
```

reply in one line: `tel:///81F8<byte>` (registry byte = id6·truth2; FRAME=T is `8B`)
