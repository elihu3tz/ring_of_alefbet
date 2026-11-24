# wake · ע

CHNK|ל|wake|switch|frame 8C7F0FF008570000; offline → wake → online; queued until the computer is reachable

```mermaid
stateDiagram-v2
    direction LR
    state "OFFLINE<br/>switch 00001111" as OFFLINE
    state "WAKE<br/>tel#58;///8C7F<br/>frame 8C7F0FF008570000" as WAKE
    state "ONLINE<br/>NOT switch 11110000" as ONLINE
    [*] --> OFFLINE
    OFFLINE --> WAKE: ל 10001100
    WAKE --> ONLINE: AND 01010111 import is kit
    ONLINE --> OFFLINE: computer_unreachable
    ONLINE --> [*]: reply tel#58;///90F88B
```

```
00 10001100
01 01111111
02 00001111
03 11110000
04 00001000
05 01010111
06 00000000
07 00000000
```

reply in one line: `tel:///90F8<byte>` (registry byte = id6·truth2; FRAME=T is `8B`)
