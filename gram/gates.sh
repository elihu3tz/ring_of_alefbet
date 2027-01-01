#!/bin/bash
# gates.sh: GRAM gates, activation and solution
# encoding = validity|value: U=00 F=10 T=11 B=01
# indent = 8
export LC_ALL=C.UTF-8

code()  { case $1 in U) echo 00;; F) echo 10;; T) echo 11;; B) echo 01;; *) echo 00;; esac; }
name()  { case $1 in 00) echo U;; 10) echo F;; 11) echo T;; 01) echo B;; esac; }

# NOT = CX: the value flips only where validity is 1 (T<->F); U and B stay
NOT()   { case $1 in T) echo F;; F) echo T;; *) echo "$1";; esac; }

# Seed: meet in the truth order F < U,B < T (Belnap): U and B meet at F
NAND_seed() {
        local a=$1 b=$2
        [[ $a == F || $b == F ]] && { echo F; return; }
        [[ $a == T ]] && { echo "$b"; return; }
        [[ $b == T ]] && { echo "$a"; return; }
        [[ $a == "$b" ]] && { echo "$a"; return; }
        echo F
}
OR()    { NOT "$(NAND "$(NOT "$1")" "$(NOT "$2")")"; }
# Single gate calls observe two NOT steps, as before.
NAND()  { NOT "$(NOT "$(NAND_seed "$1" "$2")")"; }

# x[0] = NAND_seed(a,b), x[n+1] = NOT(x[n]). Keep only the current state.
recur() {
        if [[ $# != 2 || $1 != [TFUB] || $2 != [TFUB] ]]; then
                echo "usage: gates.sh recur <T|F|U|B> <T|F|U|B>" >&2
                return 2
        fi
        local state next tick=0
        state=$(NAND_seed "$1" "$2") || return 1
        while :; do
                next=$(NOT "$state") || return 1
                (( ++tick ))
                printf 'CHNK|ל|gram|NAND|tick=%d|in=%s|out=%s\n' "$tick" "$state" "$next" || return 1
                state=$next
                sleep 1 || return 1
        done
}

XOR()   { OR "$(NAND "$1" "$(NOT "$2")")" "$(NAND "$(NOT "$1")" "$2")"; }
NOR()   { NOT "$(OR "$1" "$2")"; }
XNOR()  { NOT "$(XOR "$1" "$2")"; }

# activation: which gates live at an ident; an inactive gate returns U (validity 0)
ACTIVE() {
        local ident=$1 gate=$2
        case $ident in
                8)      [[ $gate == NOT || $gate == NAND ]] && echo T || echo F ;;
                2|4)    echo T ;;
                *)      echo U ;;
        esac
}
GATE() {
        local ident=$1 gate=$2; shift 2
        [[ $(ACTIVE "$ident" "$gate") == T ]] && "$gate" "$@" || echo U
}

# a path as two bits: i = .gitignore matches, r = the repo tracks it
PATHBIT() {
        case "$1$2" in
                00) echo U ;;
                01) echo T ;;
                10) echo F ;;
                11) echo B ;;
        esac
}

V=(T F U B)
table() {
        local g=$1
        printf '%-6s|' "$g"; for b in "${V[@]}"; do printf ' %s' "$b"; done; echo
        for a in "${V[@]}"; do
                printf '%-6s|' "$a"
                for b in "${V[@]}"; do printf ' %s' "$($g "$a" "$b")"; done
                echo
        done
}

check() {
        local id=$1 ok=T a b
        shift
        for a in T F; do for b in T F; do
                [[ $("$@" "$a" "$b") == T ]] || ok=F
        done; done
        echo "CHNK|ל|gram|check|$id|$ok"
        [[ $ok == T ]]
}
eq_nand_xor_nor()  { [[ $(XOR "$(NAND "$1" "$2")" "$(XOR "$1" "$2")") == $(NOR "$1" "$2") ]] && echo T || echo F; }
eq_not_nand_and()  { [[ $(NOT "$(NAND "$1" "$2")") == $(NAND "$1" "$2") ]] && echo T || echo F; }
eq_not_xor_xnor()  { [[ $(NOT "$(XOR "$1" "$2")") == $(XNOR "$1" "$2") ]] && echo T || echo F; }
eq_not_xor_and()   { [[ $(NOT "$(XOR "$1" "$2")") == $(NAND "$1" "$2") ]] && echo T || echo F; }

hadamard() {
        # f in +-1 over ab = 00,01,10,11 (0 -> +1, 1 -> -1); spectrum = H4 f / 4
        local g=$1 f=() s ab a b x sum
        for ab in 00 01 10 11; do
                a=$([[ ${ab:0:1} == 1 ]] && echo T || echo F)
                b=$([[ ${ab:1:1} == 1 ]] && echo T || echo F)
                [[ $($g "$a" "$b") == T ]] && f+=(-1) || f+=(1)
        done
        printf 'H4 %-5s' "$g"
        for s in 0 1 2 3; do
                sum=0
                for x in 0 1 2 3; do
                        local dot=$(( s & x )) par=0
                        while (( dot )); do (( par ^= dot & 1, dot >>= 1 )); done
                        (( sum += (par ? -1 : 1) * f[x] ))
                done
                printf ' %5s' "$(awk "BEGIN{print $sum/4}")"
        done
        echo
}

solve() {
        echo "# activation (ident: gates live; inactive = U)"
        for i in 2 4 8 3; do
                printf 'ident %s |' "$i"
                for g in NOT NAND OR NAND XOR; do printf ' %s=%s' "$g" "$(ACTIVE "$i" "$g")"; done
                echo
        done
        echo
        echo "# NOT (CX)"; for a in "${V[@]}"; do echo "NOT $a = $(NOT "$a") · NOT(NOT $a) = $(NOT "$(NOT "$a")")"; done
        echo
        for g in NAND OR NAND XOR; do echo "# $g"; table "$g"; echo; done
        echo "# gitignore bit i, repo bit r"
        for ir in 00 01 10 11; do echo "i=${ir:0:1} r=${ir:1:1} -> $(PATHBIT "${ir:0:1}" "${ir:1:1}")"; done
        echo
        echo "# Hadamard spectra (rows ab, columns s.ab)"
        for g in NAND NAND XOR NOR; do hadamard "$g"; done
        echo
        echo "# identities on the binary cases"
        local all=T
        check NAND_XOR_eq_NOR eq_nand_xor_nor || all=F
        check NOT_NAND_eq_NAND eq_not_nand_and || all=F
        check NOT_XOR_eq_XNOR eq_not_xor_xnor || all=F
        check NOT_XOR_eq_NAND  eq_not_xor_and && all=F   # expected F: NOT(XOR) is not NAND
        local inv=T; for a in "${V[@]}"; do [[ $(NOT "$(NOT "$a")") == "$a" ]] || inv=F; done
        echo "CHNK|ל|gram|check|NOT_involution_4_codes|$inv"; [[ $inv == T ]] || all=F
        echo "CHNK|ל|gram|check|inactive_returns_U|$(GATE 8 XOR T T)"; [[ $(GATE 8 XOR T T) == U ]] || all=F
        echo "CHNK|ל|gram|solve|all|$all"
        [[ $all == T ]]
}

case ${1:-solve} in
        solve)  solve ;;
        recur)  shift; recur "$@" ;;
        gate)   shift; GATE "$@" ;;
        path)   shift; PATHBIT "$@" ;;
        *)      echo "usage: gates.sh [solve | recur <a> <b> | gate <ident> <GATE> <a> <b> | path <i> <r>]"; exit 2 ;;
esac
