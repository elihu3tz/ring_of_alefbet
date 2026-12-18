* ============================================================
* SCH-K3 / IDLES / CNF TRIGGERS / NGSPICE
* SOURCE: idles.cnf (13 variables / 29 clauses)
* IDENT = 8 / AUDIT_ONLY
*
* IN  = wake verify unknown enable
* OUT = idle active state_unknown root not15 activation
*       idle_trigger active_trigger
*
* VALID = verify AND NOT(unknown)
* IDLE = VALID AND NOT(wake)
* ACTIVE = VALID AND wake
* UNKNOWN = NOT(VALID)
* ROOT = VALID AND ACTIVE
* NOT15 = NOT(ROOT)
* ACTIVATION = NOT(NOT15)
* IDLE_TRIGGER = enable AND IDLE
* ACTIVE_TRIGGER = enable AND ACTIVATION
*
* BASE85_REGISTER = IDLE + 2*ACTIVE + 4*UNKNOWN
* Base85/Base15 values are symbolic codes, not voltages.
* Triggers are level signals only, not scheduled events.
* No execution of commands, services, or external jobs.
* ============================================================

.PARAM VHIGH=1.8
.PARAM VLOW=0
.PARAM VT=0.9

VHI hi 0 {VHIGH}
VLO lo 0 {VLOW}

.SUBCKT K3IDLE wake verify unknown enable idle active state_unknown root not15 activation idle_trigger active_trigger

BVALID valid 0 V={VHIGH}*(V(verify)>{VT})*(V(unknown)<{VT})
BIDLE idle 0 V={VHIGH}*(V(valid)>{VT})*(V(wake)<{VT})
BACTIVE active 0 V={VHIGH}*(V(valid)>{VT})*(V(wake)>{VT})
BUNKNOWN state_unknown 0 V={VHIGH}*(V(valid)<{VT})
BROOT root 0 V={VHIGH}*(V(valid)>{VT})*(V(active)>{VT})
BNOT not15 0 V={VHIGH}*(V(root)<{VT})
BACT activation 0 V={VHIGH}*(V(not15)<{VT})
BTRIG_IDLE idle_trigger 0 V={VHIGH}*(V(enable)>{VT})*(V(idle)>{VT})
BTRIG_ACTIVE active_trigger 0 V={VHIGH}*(V(enable)>{VT})*(V(activation)>{VT})

.ENDS K3IDLE

* ============================================================
* 25 I/O CHANNELS
* ============================================================

* 00: SSEM activation SCH-K3 / IDENT=8
X00 hi lo hi hi idle00 active00 unk00
+ root00 not00 act00 idle_trig00 active_trig00 K3IDLE

* 01: main
X01 lo lo lo hi idle01 active01 unk01
+ root01 not01 act01 idle_trig01 active_trig01 K3IDLE

* 02: aleph
X02 lo lo lo hi idle02 active02 unk02
+ root02 not02 act02 idle_trig02 active_trig02 K3IDLE

* 03: bet
X03 lo lo lo hi idle03 active03 unk03
+ root03 not03 act03 idle_trig03 active_trig03 K3IDLE

* 04: gimel register
X04 lo lo lo hi idle04 active04 unk04
+ root04 not04 act04 idle_trig04 active_trig04 K3IDLE

* 05: het
X05 lo lo lo hi idle05 active05 unk05
+ root05 not05 act05 idle_trig05 active_trig05 K3IDLE

* 06: tet
X06 lo lo lo hi idle06 active06 unk06
+ root06 not06 act06 idle_trig06 active_trig06 K3IDLE

* 07: yod
X07 lo lo lo hi idle07 active07 unk07
+ root07 not07 act07 idle_trig07 active_trig07 K3IDLE

* 08: kaf
X08 lo lo lo hi idle08 active08 unk08
+ root08 not08 act08 idle_trig08 active_trig08 K3IDLE

* 09: lamed local
X09 lo lo lo hi idle09 active09 unk09
+ root09 not09 act09 idle_trig09 active_trig09 K3IDLE

* 10: mem
X10 lo lo lo hi idle10 active10 unk10
+ root10 not10 act10 idle_trig10 active_trig10 K3IDLE

* 11: nun
X11 lo lo lo hi idle11 active11 unk11
+ root11 not11 act11 idle_trig11 active_trig11 K3IDLE

* 12: samekh
X12 lo lo lo hi idle12 active12 unk12
+ root12 not12 act12 idle_trig12 active_trig12 K3IDLE

* 13: ayin
X13 lo lo lo hi idle13 active13 unk13
+ root13 not13 act13 idle_trig13 active_trig13 K3IDLE

* 14: pe
X14 lo lo lo hi idle14 active14 unk14
+ root14 not14 act14 idle_trig14 active_trig14 K3IDLE

* 15: qof
X15 lo lo lo hi idle15 active15 unk15
+ root15 not15 act15 idle_trig15 active_trig15 K3IDLE

* 16: resh
X16 lo lo lo hi idle16 active16 unk16
+ root16 not16 act16 idle_trig16 active_trig16 K3IDLE

* 17: tav
X17 lo lo lo hi idle17 active17 unk17
+ root17 not17 act17 idle_trig17 active_trig17 K3IDLE

* 18: ring clock
X18 lo lo lo hi idle18 active18 unk18
+ root18 not18 act18 idle_trig18 active_trig18 K3IDLE

* 19: guard retry
X19 lo lo lo hi idle19 active19 unk19
+ root19 not19 act19 idle_trig19 active_trig19 K3IDLE

* 20: link-fetch child result
X20 lo lo lo hi idle20 active20 unk20
+ root20 not20 act20 idle_trig20 active_trig20 K3IDLE

* 21: supervisor 5-min check (disabled)
X21 lo lo lo lo idle21 active21 unk21
+ root21 not21 act21 idle_trig21 active_trig21 K3IDLE

* 22: supervisor 1-min guard check (disabled)
X22 lo lo lo lo idle22 active22 unk22
+ root22 not22 act22 idle_trig22 active_trig22 K3IDLE

* 23: supervisor 1-min guard check (disabled)
X23 lo lo lo lo idle23 active23 unk23
+ root23 not23 act23 idle_trig23 active_trig23 K3IDLE

* 24: guard waiting sweep (disabled)
X24 lo lo lo lo idle24 active24 unk24
+ root24 not24 act24 idle_trig24 active_trig24 K3IDLE


* ============================================================
* ISOLATED TEST VECTORS
* ============================================================
* Known idle -> idle_trigger=1.8
XTEST_IDLE lo hi lo hi test_idle test_active0 test_unk0
+ test_root0 test_not0 test_act0 test_idle_trig test_active_trig0 K3IDLE
* Known active -> active_trigger=1.8
XTEST_ACTIVE hi hi lo hi test_idle1 test_active test_unk1
+ test_root1 test_not1 test_act1 test_idle_trig1 test_active_trig K3IDLE

.CONTROL
OP
PRINT V(idle00) V(idle01) V(idle02) V(idle03) V(idle04)
PRINT V(unk00) V(unk01) V(unk02) V(unk03) V(unk04)
PRINT V(idle_trig00) V(idle_trig01) V(idle_trig02) V(idle_trig03) V(idle_trig04)
PRINT V(active_trig00) V(active_trig01) V(active_trig02) V(active_trig03) V(active_trig04)
PRINT V(idle05) V(idle06) V(idle07) V(idle08) V(idle09)
PRINT V(unk05) V(unk06) V(unk07) V(unk08) V(unk09)
PRINT V(idle_trig05) V(idle_trig06) V(idle_trig07) V(idle_trig08) V(idle_trig09)
PRINT V(active_trig05) V(active_trig06) V(active_trig07) V(active_trig08) V(active_trig09)
PRINT V(idle10) V(idle11) V(idle12) V(idle13) V(idle14)
PRINT V(unk10) V(unk11) V(unk12) V(unk13) V(unk14)
PRINT V(idle_trig10) V(idle_trig11) V(idle_trig12) V(idle_trig13) V(idle_trig14)
PRINT V(active_trig10) V(active_trig11) V(active_trig12) V(active_trig13) V(active_trig14)
PRINT V(idle15) V(idle16) V(idle17) V(idle18) V(idle19)
PRINT V(unk15) V(unk16) V(unk17) V(unk18) V(unk19)
PRINT V(idle_trig15) V(idle_trig16) V(idle_trig17) V(idle_trig18) V(idle_trig19)
PRINT V(active_trig15) V(active_trig16) V(active_trig17) V(active_trig18) V(active_trig19)
PRINT V(idle20) V(idle21) V(idle22) V(idle23) V(idle24)
PRINT V(unk20) V(unk21) V(unk22) V(unk23) V(unk24)
PRINT V(idle_trig20) V(idle_trig21) V(idle_trig22) V(idle_trig23) V(idle_trig24)
PRINT V(active_trig20) V(active_trig21) V(active_trig22) V(active_trig23) V(active_trig24)
PRINT V(test_idle_trig) V(test_active_trig0)
PRINT V(test_idle_trig1) V(test_active_trig)
.ENDC

* EXPECTED CHANNELS 00..24:
* IDLE=0, ACTIVE=0, UNKNOWN=1, ROOT=0, NOT15=1,
* ACTIVATION=0, IDLE_TRIGGER=0, ACTIVE_TRIGGER=0.
* BASE85_REGISTER=4 (UNKNOWN)
* Expected isolated test outputs:
* test_idle_trig=1.8, test_active_trig0=0
* test_idle_trig1=0, test_active_trig=1.8
* CNF truth-table comparison: PASS
* SPICE simulation: NOT_RUN

.END
