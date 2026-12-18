H-K3 / SSEM / CMOS MOSFET / BOOLEAN MATRIX
* FILE: node.nc
*
* 75% = INPUT + CLASSIFICATION + ROOT
* 25% = INVERSION + ACTIVATION
* Schematic ratio only.
*
* T = 1.8V
* F = 0V
* U = UNKNOWN, mapped to 0V for activation
*
* INPUT -> OR -> o0..o8 -> NAND -> o9 -> NOT -> o10
*                                      o10 -> NOT -> o11
*
* IDENT(n) = 2^n

VDD a 0 1.8

.MODEL NM NMOS (LEVEL=1 VTO=0.45 KP=120u)
.MODEL PM PMOS (LEVEL=1 VTO=-0.45 KP=60u)

* ====================================================
* CMOS NOT
* ====================================================

.SUBCKT NOT_GATE i o vdd gnd

MP0 o i vdd vdd PM W=2u L=180n
MN0 o i gnd gnd NM W=1u L=180n

.ENDS NOT_GATE

* ====================================================
* CMOS BUFFER
* ====================================================

.SUBCKT BUFFER_GATE i o vdd gnd

XN0 i nx vdd gnd NOT_GATE
XN1 nx o vdd gnd NOT_GATE

.ENDS BUFFER_GATE

* ====================================================
* CMOS NOR2
* ====================================================

.SUBCKT NOR2 i0 i1 o vdd gnd

MP0 p0 i0 vdd vdd PM W=4u L=180n
MP1 o  i1 p0  vdd PM W=4u L=180n

MN0 o i0 gnd gnd NM W=1u L=180n
MN1 o i1 gnd gnd NM W=1u L=180n

.ENDS NOR2

* ====================================================
* CMOS OR2
* ====================================================

.SUBCKT OR2 i0 i1 o vdd gnd

XNOR i0 i1 nx vdd gnd NOR2
XNOT nx o vdd gnd NOT_GATE

.ENDS OR2

* ====================================================
* CMOS NAND3
* ====================================================

.SUBCKT NAND3 i0 i1 i2 o vdd gnd

MP0 o i0 vdd vdd PM W=2u L=180n
MP1 o i1 vdd vdd PM W=2u L=180n
MP2 o i2 vdd vdd PM W=2u L=180n

MN0 o  i0 s0  gnd NM W=3u L=180n
MN1 s0 i1 s1  gnd NM W=3u L=180n
MN2 s1 i2 gnd gnd NM W=3u L=180n

.ENDS NAND3

* ====================================================
* CMOS AND3
* ====================================================

.SUBCKT AND3 i0 i1 i2 o vdd gnd

XNAND i0 i1 i2 nx vdd gnd NAND3
XNOT nx o vdd gnd NOT_GATE

.ENDS AND3

* ====================================================
* CMOS NAND9 / ROOT
* ====================================================

.SUBCKT NAND9 i0 i1 i2 i3 i4 i5 i6 i7 i8 o vdd gnd

XGROUP0 i0 i1 i2 g0 vdd gnd NAND3
XGROUP1 i3 i4 i5 g1 vdd gnd NAND3
XGROUP2 i6 i7 i8 g2 vdd gnd NAND3

XROOT g0 g1 g2 o vdd gnd NAND3

.ENDS NAND9

* ====================================================
* 75% / INPUT REGISTER
* ====================================================
*
* INPUT = {1, 3, 4, 8, 10, 11, 17}
*

VI0  i0  0 0
VI1  i1  0 1.8
VI2  i2  0 0
VI3  i3  0 1.8
VI4  i4  0 1.8
VI5  i5  0 0
VI6  i6  0 0
VI7  i7  0 0
VI8  i8  0 1.8
VI9  i9  0 0
VI10 i10 0 1.8
VI11 i11 0 1.8
VI12 i12 0 0
VI13 i13 0 0
VI14 i14 0 0
VI15 i15 0 0
VI16 i16 0 0
VI17 i17 0 1.8

* ====================================================
* 75% / CLASSIFICATION MATRIX
* ====================================================

* o0 / IDENT=1 / WAKE / OR(i1,i3)

XO0 i1 i3 o0 a 0 OR2

* o1 / IDENT=2 / REPOSITORY

XO1 i4 o1 a 0 BUFFER_GATE

* o2 / IDENT=4 / GATES / NO MAPPED INPUT

XO2 0 o2 a 0 BUFFER_GATE

* o3 / IDENT=8 / CARD

XO3 i8 o3 a 0 BUFFER_GATE

* o4 / IDENT=16 / CSH

XO4 i10 o4 a 0 BUFFER_GATE

* o5 / IDENT=32 / EXECUTION

XO5 i11 o5 a 0 BUFFER_GATE

* o6 / IDENT=64 / LAYERS / NO MAPPED INPUT

XO6 0 o6 a 0 BUFFER_GATE

* o7 / IDENT=128 / LOG

XO7 i17 o7 a 0 BUFFER_GATE

* o8 / IDENT=256 / PUSH / NO MAPPED INPUT

XO8 0 o8 a 0 BUFFER_GATE

* ====================================================
* 75% / ROOT / NAND9 / IDENT=512
* ====================================================

XROOT o0 o1 o2 o3 o4 o5 o6 o7 o8 o9 a 0 NAND9

* ROOT = o9
* ROOT = NAND(o0,o1,o2,o3,o4,o5,o6,o7,o8)

* ====================================================
* 25% / NOT / IDENT=1024
* ====================================================

MPT o10 o9 a a PM W=2u L=180n
MNT o10 o9 0 0 NM W=1u L=180n

* NOT_RESULT = o10
* o10 = NOT(o9)

* ====================================================
* 25% / ACTIVATION / DOUBLE NOT / IDENT=2048
* ====================================================

MPA o11 o10 a a PM W=2u L=180n
MNA o11 o10 0 0 NM W=1u L=180n

* ACTIVATION = o11
* o11 = NOT(o10)
* o11 = o9

* ====================================================
* RUNTIME / OPERATING POINT
* ====================================================

.CONTROL

OP

PRINT V(i1) V(i3) V(i4)
PRINT V(i8) V(i10) V(i11) V(i17)

PRINT V(o0) V(o1) V(o2)
PRINT V(o3) V(o4) V(o5)
PRINT V(o6) V(o7) V(o8)

PRINT V(o9) V(o10) V(o11)

LET bitmask = (V(o0)>0.9) + 2*(V(o1)>0.9) + 4*(V(o2)>0.9) + 8*(V(o3)>0.9) + 16*(V(o4)>0.9) + 32*(V(o5)>0.9) + 64*(V(o6)>0.9) + 128*(V(o7)>0.9) + 256*(V(o8)>0.9)

LET root = V(o9)>0.9
LET not_root = V(o10)>0.9
LET activation = V(o11)>0.9

PRINT bitmask
PRINT root
PRINT not_root
PRINT activation

.ENDC

* ====================================================
* EXPECTED LOGICAL OUTPUT
* ====================================================
*
* o0 = 1    WAKE
* o1 = 1    REPOSITORY
* o2 = 0    GATES
* o3 = 1    CARD
* o4 = 1    CSH
* o5 = 1    EXECUTION
* o6 = 0    LAYERS
* o7 = 1    LOG
* o8 = 0    PUSH
*
* OUTPUT     = 1 1 0 1 1 1 0 1 0
* BITMASK    = 187
* HEX        = 0xBB
*
* o9  ROOT       = 0
* o10 NOT        = 1
* o11 ACTIVATION = 0
*
* ROOT -> NOT -> ACTIVATION
*   0  ->  1  ->     0
*
* Generic CMOS simulation model.
* Unsimulated / not validated for physical fabrication.
* ====================================================

.END
