# wake · tn

CHNK|ל|wake|switch|frame 8CCF01FE01570000; offline → wake → online; queued until the computer is reachable

```mermaid
stateDiagram-v2
    direction LR
    state "OFFLINE<br/>switch 00000001" as OFFLINE
    state "WAKE<br/>tel#58;///8CCF<br/>frame 8CCF01FE01570000" as WAKE
    state "ONLINE<br/>NOT switch 11111110" as ONLINE
    [*] --> OFFLINE
    OFFLINE --> WAKE: ל 10001100
    WAKE --> ONLINE: AND 01010111 import is kit
    ONLINE --> OFFLINE: computer_unreachable
    ONLINE --> [*]: reply tel#58;///9AF88B
```

```
00 10001100
01 11001111
02 00000001
03 11111110
04 00000001
05 01010111
06 00000000
07 00000000
```

reply in one line: `tel:///9AF8<byte>` (registry byte = id6·truth2; FRAME=T is `8B`)
