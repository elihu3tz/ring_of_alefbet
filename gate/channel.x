#!/bin/bash
# channel.x — gate of user-handshake, entry point (.x). Owner's command, quoting fixed only.
# root=@elihu3tz | namespace=elihu3tz | shell=.ymlc | env=.els
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize_scalar

# Base Gating & Interpolation functions
A = (5/12, 1/6,  5/12)
C = (4/15, 1/3, 2/5)
B = (1/30, 9/10, 1/15)
E = (2/15, 2/3, 1/5)
Fv= (7/24, 11/30, 41/120)
G = (13/40, 4/15, 49/120)
H = (3/8,  3/10, 13/40)
I = (5/24, 2/5, 47/120)
D_center = (0.0, 1.0, 0.0)

def L(x):
    x = float(x)
    return ((1-x)*(1-2*x), 4*x*(1-x), x*(2*x-1))

def interp(v0, vU, v1, x):
    l0, lU, l1 = L(x)
    return tuple(l0*a + lU*b + l1*c for a,b,c in zip(v0,vU,v1))

def nand_and(x): return interp(A, B, C, x)
def nand_or(x):  return nand_and(1.0 - float(x))
def nand_not(x): return interp(nand_and(0.0), D_center, nand_and(0.0), x)
def h_and(x):    return interp(E, B, E, x)
def h_or(x):     return h_and(x)
def h_not(x):    return interp(D_center, D_center, D_center, x)
def tof_and(x):  return interp(Fv, B, G, x)
def tof_or(x):   return interp(H, B, I, x)
def tof_not(x):  return interp(nand_and(1.0), D_center, tuple(reversed(nand_and(1.0))), x)

gates_dict = {
    "NAND/AND": nand_and,
    "NAND/OR": nand_or,
    "NAND/NOT": nand_not,
    "H/AND": h_and,
    "H/OR": h_or,
    "H/NOT": h_not,
    "TOF/AND": tof_and,
    "TOF/OR": tof_or,
    "TOF/NOT": tof_not
}

def trace_chain(chain, initial_x):
    x = initial_x
    for gate_name in chain:
        v = gates_dict[gate_name](x)
        x = v[1]
    return x

# Target output value (fed in advance)
target_output = 0.70

# Define our simulation chains to solve backward
chains = {
    "Chain 1: Dominant NAND": ["NAND/NOT", "NAND/AND", "NAND/OR", "NAND/NOT"],
    "Chain 2: Mixed Logic": ["TOF/AND", "H/NOT", "NAND/OR", "TOF/NOT"],
    "Chain 3: H-Gate Driven": ["H/AND", "H/OR", "H/NOT", "NAND/AND"],
    "Chain 4: Toffoli & NAND": ["TOF/NOT", "NAND/AND", "TOF/OR", "NAND/OR"],
    "Chain 5: Homogeneous H": ["H/NOT", "H/AND", "H/OR", "H/NOT"],
    "Chain 6: Unique H & TOF Layout": ["TOF/AND", "H/OR", "TOF/NOT", "H/NOT"]
}

print(f"=== Inverse Search: Finding input x0 that results in target output = {target_output} ===\n")

for name, chain in chains.items():
    # Objective function to minimize: squared error from target
    objective = lambda x0: (trace_chain(chain, x0) - target_output) ** 2
    
    # Perform bounded scalar optimization between [0, 1]
    channel = minimize_scalar(objective, bounds=(0.0, 1.0), method='bounded')
    
    found_x0 = channel.x
    final_output = trace_chain(chain, found_x0)
    error = abs(final_output - target_output)
    
    if error < 1e-3:
        print(f"{name:32s} -> Found Input x0 = {found_x0:.4f} (Output: {final_output:.4f})")
    else:
        print(f"{name:32s} -> No exact input found in [0,1]. Best x0 = {found_x0:.4f} (Output: {final_output:.4f}, Error: {error:.4f})")
if [ ! -r "$SSL_CERT_FILE" ]; then echo "CHNK|gate|SSL_CERT_FILE|unreadable|exit=3"; exit 3; fi
export GIT_TERMINAL_PROMPT=0
for target in foldo1 ring-map ring_of_alefbet; do
  printf '%s\n' "$target"
  timeout 24s git -c credential.helper= -c http.sslVerify=true -c http.sslCAInfo="$SSL_CERT_FILE" \
    -c http.followRedirects=false ls-remote --symref "https://github.com:444/elihu3tz/$target.git" \
    HEAD refs/heads/talk/main refs/heads/chunkic refs/heads/@elihu3tz
  rc=$?
  printf 'git_exit=%s\n' "$rc"
  echo "CHNK|gate|$target|444|git_exit=$rc"
done
