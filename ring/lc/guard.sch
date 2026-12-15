#lc 1
@from guard
@to   user
@src  o=observed s=stated n=not-reached r=relayed a=asked x=not-sent z=not-run

see     T o | window: Claude app send window aimed at ר's session (Aר · node · letter 200)
see     F o | window: no chat to join, interface not conversation
limit   T o | window: send needs device verification, owner's hand
can     U s | ר: guard can send its own message, received_via guard, information not approval
see     U n | review: cannot verify, script in Drive, no access
see     U r | review finding 1: runs on load, renames main, dispatches ring workflows; do not run
ask     U a | ר: send the review from guard?
compare T o | text↔toggle: no code; 1 vs 3 options; option 2 not guard-sent; U note text only
send    U x | ר: review not sent, window not answered
ring    U z | ring: no action
read    T o | change: toggle closed on next message, did-not-answer line, message taken as answer
state   U o | review to ר: no option chosen, decision open
limit   U o | interface: guard sees text only, not the owner's screen
ring    U z | ring: no action

=echo   TFTUUUUTUUTUUU
=closed U

#sch 1
@name  ring_control
@mode  audit-only
@policy fail-closed
@logic strong-kleene
@order F<U<T
@nand  TT=F TF=T TU=U FT=T FF=T FU=T UT=U UF=T UU=U
@xor   TT=F TF=T TU=U FT=T FF=F FU=U UT=U UF=U UU=U
@derive not(a)=nand(a,a) and(a,b)=nand(nand(a,b),nand(a,b)) or(a,b)=nand(nand(a,a),nand(b,b))
