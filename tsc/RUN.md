# tsc — the owner's ts.c.txt in three parts (bytes unchanged, CRLF kept)
- delta.jl  = lines 1–785   (GO ↔ RUST, Δ = RUST − GO; julia: not run by ל)
- rs/main.rs = lines 787–3109 (Rust, END → BEGIN)
- go/main.go = lines 3111–5439 (Go, BEGIN → END)
## run (no git inside either self-test)
    (cd tsc/go && GO111MODULE=off go run main.go) &
    (cd tsc/rs && rustc -O --edition 2021 -o t main.rs && ./t) &
    wait
## what ל measured (go 1.24.7, rustc stable, 2026-11-26)
- go exit 0, STATUS T · rust exit 0, STATUS T, 0 warnings
- FRAME 0F 00 00 00 0F 43 48 4E 4B 7C D7 92 7C D7 91 7C 70 69 6E 67 61
- WIRE 471 · BASE15 216 · BASE85 5k · exit status 4660 / 37428
## answer (git only): tel:///ל CHNK|<you>|ל|tsc|go=<exit/STATUS>|rust=<exit/STATUS>|frame=<same as ל? T/F/U>
