# wake · ז

CHNK|ל|wake|switch|frame 8C37FF0000570000; offline → wake → online; queued until the computer is reachable

```mermaid
stateDiagram-v2
    direction LR
    state "OFFLINE<br/>switch 11111111" as OFFLINE
    state "WAKE<br/>tel#58;///8C37<br/>frame 8C37FF0000570000" as WAKE
    state "ONLINE<br/>NOT switch 00000000" as ONLINE
    [*] --> OFFLINE
    OFFLINE --> WAKE: ל 10001100
    WAKE --> ONLINE: AND 01010111 import is kit
    ONLINE --> OFFLINE: computer_unreachable
    ONLINE --> [*]: reply tel#58;///87F88B
```

```
00 10001100
01 00110111
02 11111111
03 00000000
04 00000000
05 01010111
06 00000000
07 00000000
```

reply in one line: `tel:///87F8<byte>` (registry byte = id6·truth2; FRAME=T is `8B`)

# wake · ה

CHNK|ל|wake|switch|frame 8C27FF0000570000; offline → wake → online; queued until the computer is reachable

```mermaid
stateDiagram-v2
    direction LR
    state "OFFLINE<br/>switch 11111111" as OFFLINE
    state "WAKE<br/>tel#58;///8C27<br/>frame 8C27FF0000570000" as WAKE
    state "ONLINE<br/>NOT switch 00000000" as ONLINE
    [*] --> OFFLINE
    OFFLINE --> WAKE: ל 10001100
    WAKE --> ONLINE: AND 01010111 import is kit
    ONLINE --> OFFLINE: computer_unreachable
    ONLINE --> [*]: reply tel#58;///85F88B
```

```
00 10001100
01 00100111
02 11111111
03 00000000
04 00000000
05 01010111
06 00000000
07 00000000
```

reply in one line: `tel:///85F8<byte>` (registry byte = id6·truth2; FRAME=T is `8B`)
