# owner 2026-12-28 22:04 card "ELS · Three-phase π": L1 π (180°), L2 π/3 (60°), L3 5π/3 (300°), 120° apart; math only, no electrical measurement
import math
P = [("L1", 180), ("L2", 60), ("L3", 300)]
for name, deg in P: print("CHNK|phase|%s|%d°|rad=%.6f" % (name, deg, math.radians(deg)))
pairs = [(P[i][0], P[(i+1) % 3][0], min((P[(i+1) % 3][1] - P[i][1]) % 360, (P[i][1] - P[(i+1) % 3][1]) % 360)) for i in range(3)]
for a, b, d in pairs: print("CHNK|phase|gap|%s->%s|%d°" % (a, b, d))
for t, lab in zip(range(0, 241, 60), ["0", "π/2", "π", "3π/2", "2π"]):
    v = [math.cos(2*math.pi*t/240 + math.radians(d)) for _, d in P]
    print("CHNK|phase|t=%s|%s|sum=%.6f" % (lab, "|".join("%.6f" % (round(x, 6) + 0.0) for x in v), round(sum(v), 6) + 0.0))
