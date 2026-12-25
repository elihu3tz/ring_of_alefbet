# wave — closed by format

```
i0..i17 (inputs)        HELPER (env, ino, nin, 4×ACK, gate_ok)
      │                         │
      ▼                         ▼
 o0..o8         (as given by the owner)
 o9  ROOT       = NAND9(o0..o8)          ← all nine must be 1
 o10 NOT_ROOT   = NOT(o9)
 o11 ACTIVATION = NOT(o10) = o9
 o12..o18       = NOT(o11..o17)         ← wave: 7 steps, odd parity
                  o12=¬o9 o13=o9 o14=¬o9 o15=o9 o16=¬o9 o17=o9 o18=¬o9
 ready          = input, U until a source is given
 main_valid     = ready ∧ o11           (K3: ready=U, o11=1 → U; o11=0 → F)
      │
      ▼  the wave closes on the exit bit
 EXIT: b0 = o18 = NOT(ACTIVATION), b1..b7 = 0
   ACTIVATION=1 → o18=0 → 00000000 → EXIT 0  SUCCESS
   ACTIVATION=0 → o18=1 → 00000001 → EXIT 1  GENERAL_FAILURE
      │
      ▼
 MATCH8 = NOT(NAND8) = NAND8 on bits or their complements → one indicator lights (e00, e01, …)
```

Check: `bash gram/wave.sh`
