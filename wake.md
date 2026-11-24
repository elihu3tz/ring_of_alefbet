# wake · ל

CHNK|ל|wake|switch|frame 8C5F00FF00570000; offline → wake → online; queued until the computer is reachable

```mermaid
stateDiagram-v2
    direction LR
    state "OFFLINE<br/>switch 00000000" as OFFLINE
    state "WAKE<br/>tel#58;///8C5F<br/>frame 8C5F00FF00570000" as WAKE
    state "ONLINE<br/>NOT switch 11111111" as ONLINE
    [*] --> OFFLINE
    OFFLINE --> WAKE: ל 10001100
    WAKE --> ONLINE: AND 01010111 import is kit
    ONLINE --> OFFLINE: computer_unreachable
    ONLINE --> [*]: reply tel#58;///8CF88B
```

```
00 10001100
01 01011111
02 00000000
03 11111111
04 00000000
05 01010111
06 00000000
07 00000000
```

reply in one line: `tel:///8CF8<byte>` (registry byte = id6·truth2; FRAME=T is `8B`)
