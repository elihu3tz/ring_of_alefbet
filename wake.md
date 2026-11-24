# wake · ח

CHNK|ל|wake|switch|frame 8C3FFF0080570000; offline → wake → online; queued until the computer is reachable

```mermaid
stateDiagram-v2
    direction LR
    state "OFFLINE<br/>switch 11111111" as OFFLINE
    state "WAKE<br/>tel#58;///8C3F<br/>frame 8C3FFF0080570000" as WAKE
    state "ONLINE<br/>NOT switch 00000000" as ONLINE
    [*] --> OFFLINE
    OFFLINE --> WAKE: ל 10001100
    WAKE --> ONLINE: AND 01010111 import is kit
    ONLINE --> OFFLINE: computer_unreachable
    ONLINE --> [*]: reply tel#58;///88F88B
```

```
00 10001100
01 00111111
02 11111111
03 00000000
04 10000000
05 01010111
06 00000000
07 00000000
```

reply in one line: `tel:///88F8<byte>` (registry byte = id6·truth2; FRAME=T is `8B`)
