# NEG — tsc self-test, negated (ל, at the owner's toggle "שלילה במקביל")
base: ל-fork-tsc 9fe9e9a · clean run: go exit 0 STATUS T · rust exit 0 STATUS T
| mutant | negated assert | go | rust |
|---|---|---|---|
| torn  | U → not U | exit 1 panic TORN_LINE | exit 101 main.rs:152 |
| wrong | F → not F | exit 1 panic CHECKSUM  | exit 101 main.rs:141 |
| short | U → not U | exit 1 panic CUT_SHORT | exit 101 main.rs:133 |
NOT(test) fails 6/6 → every assert is live: T
the same bytes are this blob, the keep tree's tsc/NEG.md, and the note on the keep commit: one blob
