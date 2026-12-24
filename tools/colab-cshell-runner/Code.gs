/**
 * Google Apps Script: Colab & C-Shell (csh) Notebook Runner
 * 
 * This script provides a Google Workspace add-on / container-bound menu and UI
 * to extract code cells from the provided Jupyter Notebook JSON, package them
 * into a standalone Python module/script ready for C-Shell (csh/tcsh) execution,
 * save the artifacts to Google Drive, and open/trigger Google Colab.
 */

// Configuration constants
const NOTEBOOK_FILENAME = "atzmoni_equivalence_pipeline.ipynb";
const CSH_WRAPPER_FILENAME = "run_pipeline.tcsh";
const PYTHON_SCRIPT_FILENAME = "run_pipeline.py";
const PYTHON_COMPILED_FILENAME = "run_pipeline.pyc";
const OUTPUT_FOLDER_NAME = "Colab_CShell_Runs";

/**
 * Runs automatically when the spreadsheet or document is opened.
 * Adds a custom menu to the Google Workspace UI.
 */
function onOpen() {
  try {
    const ui = SpreadsheetApp.getUi();
    ui.createMenu('🚀 Colab & C-Shell Runner')
      .addItem('פתח ממשק הרצה (Open Runner UI)', 'showRunnerSidebar')
      .addSeparator()
      .addItem('ייצא סקריפט C-Shell ו-Python לדרייב', 'exportCShellPackageToDrive')
      .addItem('הכן והפעל מחברת ב-Google Colab', 'prepareAndOpenColab')
      .addToUi();
  } catch (e) {
    Logger.log("Menu initialization skipped (not bound to Sheets UI): " + e.message);
  }
}

/**
 * Displays an HTML sidebar for interactive control and C-Shell command generation.
 */
function showRunnerSidebar() {
  const htmlContent = `
    <!DOCTYPE html>
    <html dir="rtl" lang="he">
    <head>
      <base target="_top">
      <style>
        body {
          font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
          background-color: #f8f9fa;
          color: #202124;
          padding: 16px;
          margin: 0;
        }
        h2 {
          font-size: 18px;
          color: #1a73e8;
          margin-top: 0;
          border-bottom: 1px solid #dadce0;
          padding-bottom: 8px;
        }
        .card {
          background: #ffffff;
          border: 1px solid #dadce0;
          border-radius: 8px;
          padding: 12px;
          margin-bottom: 14px;
          box-shadow: 0 1px 2px rgba(0,0,0,0.05);
        }
        .btn {
          display: block;
          width: 100%;
          padding: 10px;
          margin-bottom: 8px;
          border: none;
          border-radius: 6px;
          font-size: 14px;
          font-weight: 600;
          cursor: pointer;
          transition: background 0.2s;
        }
        .btn-primary {
          background-color: #1a73e8;
          color: white;
        }
        .btn-primary:hover {
          background-color: #1557b0;
        }
        .btn-secondary {
          background-color: #e8f0fe;
          color: #1967d2;
        }
        .btn-secondary:hover {
          background-color: #d2e3fc;
        }
        pre {
          background: #282c34;
          color: #abb2bf;
          padding: 10px;
          border-radius: 6px;
          font-size: 11px;
          direction: ltr;
          text-align: left;
          overflow-x: auto;
        }
        #status {
          font-size: 13px;
          margin-top: 10px;
          padding: 8px;
          border-radius: 4px;
          display: none;
        }
        .success { background: #e6f4ea; color: #137333; display: block !important; }
        .error { background: #fce8e6; color: #c5221f; display: block !important; }
      </style>
    </head>
    <body>
      <h2>סביבת הרצה: Colab + C-Shell</h2>
      
      <div class="card">
        <p style="font-size: 13px; margin-top: 0;">
          כלי זה ממיר את מחברת ה-Colab לקובץ ריצה מאוחד ומייצר מעטפת <b>C-Shell (csh)</b> להרצה מקומית או בענן.
        </p>
        <button class="btn btn-primary" onclick="runColabPrep()">1. צור מחברת ופתח ב-Colab</button>
        <button class="btn btn-secondary" onclick="runCShellExport()">2. ייצא חבילת C-Shell לדרייב</button>
      </div>

      <div class="card">
        <strong style="font-size: 13px;">פקודת הרצה בטרמינל C-Shell (tcsh + hex7 + .pyc):</strong>
        <pre>#!/bin/tcsh
setenv PYTHONPATH \${PWD}
setenv HEX7_ATTR 71
chmod +x run_pipeline.tcsh
./run_pipeline.tcsh</pre>
      </div>

      <div id="status"></div>

      <script>
        function showStatus(msg, isError) {
          const el = document.getElementById('status');
          el.innerHTML = msg;
          el.className = isError ? 'error' : 'success';
        }

        function runColabPrep() {
          showStatus('מכין קבצים ב-Google Drive...', false);
          google.script.run
            .withSuccessHandler(function(res) {
              showStatus('המחברת מוכנה! <a href="' + res.colabUrl + '" target="_blank">לחץ כאן לפתיחה ב-Colab</a>', false);
              window.open(res.colabUrl, '_blank');
            })
            .withFailureHandler(function(err) {
              showStatus('שגיאה: ' + err.message, true);
            })
            .prepareAndOpenColab();
        }

        function runCShellExport() {
          showStatus('מייצא סקריפטים לסביבת C-Shell...', false);
          google.script.run
            .withSuccessHandler(function(res) {
              showStatus('הקבצים נשמרו בתיקייה: <b>' + res.folderName + '</b><br><a href="' + res.folderUrl + '" target="_blank">פתח תיקייה ב-Drive</a>', false);
            })
            .withFailureHandler(function(err) {
              showStatus('שגיאה: ' + err.message, true);
            })
            .exportCShellPackageToDrive();
        }
      </script>
    </body>
    </html>
  `;

  const htmlOutput = HtmlService.createHtmlOutput(htmlContent)
    .setTitle('Colab C-Shell Runner')
    .setWidth(340);
  SpreadsheetApp.getUi().showSidebar(htmlOutput);
}

/**
 * Generates the TENEX C-Shell (tcsh) wrapper script with hex7 color attributes
 * (Background = 7 [White], Foreground = 0..F) and automatic .py -> .pyc compilation
 * so all Python execution runs from compiled .pyc bytecode inside tcsh.
 * 
 * @return {string} Complete tcsh script content.
 */
function buildCShellScript_() {
  return [
    "#!/bin/tcsh -f",
    "# =============================================================================",
    "# TENEX C-Shell (tcsh) Execution Wrapper with hex7 Color Palette & .pyc Compiler",
    "#",
    "# Color attributes are specified by TWO hex digits -- the first",
    "# corresponds to the background (7 = White); the second the foreground:",
    "#   0 = Black       8 = Gray",
    "#   1 = Blue        9 = Light Blue",
    "#   2 = Green       A = Light Green",
    "#   3 = Aqua        B = Light Aqua",
    "#   4 = Red         C = Light Red",
    "#   5 = Purple      D = Light Purple",
    "#   6 = Yellow      E = Light Yellow",
    "#   7 = White       F = Bright White",
    "# =============================================================================",
    "",
    "echo \"[TCSH] Initializing TENEX C-Shell environment...\"",
    "setenv PYTHONUNBUFFERED 1",
    "setenv MPLBACKEND Agg",
    "setenv OUTPUT_DIR \"equivalence_output\"",
    "setenv PYC_OUT \"" + PYTHON_COMPILED_FILENAME + "\"",
    "",
    "# Configure hex7 color palette (Background 7 = White [47m], Foreground 0..F)",
    "if (! $?HEX7_ATTR) setenv HEX7_ATTR \"71\"",
    "set ESC = `printf '\\033'`",
    "set HEX7_BG_WHITE = \"${ESC}[47m\"",
    "set HEX7_0_BLACK  = \"${HEX7_BG_WHITE}${ESC}[30m\"",
    "set HEX7_1_BLUE   = \"${HEX7_BG_WHITE}${ESC}[34m\"",
    "set HEX7_2_GREEN  = \"${HEX7_BG_WHITE}${ESC}[32m\"",
    "set HEX7_3_AQUA   = \"${HEX7_BG_WHITE}${ESC}[36m\"",
    "set HEX7_4_RED    = \"${HEX7_BG_WHITE}${ESC}[31m\"",
    "set HEX7_5_PURPLE = \"${HEX7_BG_WHITE}${ESC}[35m\"",
    "set HEX7_6_YELLOW = \"${HEX7_BG_WHITE}${ESC}[33m\"",
    "set HEX7_7_WHITE  = \"${HEX7_BG_WHITE}${ESC}[37m\"",
    "set HEX7_8_GRAY   = \"${HEX7_BG_WHITE}${ESC}[90m\"",
    "set HEX7_9_LBLUE  = \"${HEX7_BG_WHITE}${ESC}[94m\"",
    "set HEX7_A_LGREEN = \"${HEX7_BG_WHITE}${ESC}[92m\"",
    "set HEX7_B_LAQUA  = \"${HEX7_BG_WHITE}${ESC}[96m\"",
    "set HEX7_C_LRED   = \"${HEX7_BG_WHITE}${ESC}[91m\"",
    "set HEX7_D_LPURP  = \"${HEX7_BG_WHITE}${ESC}[95m\"",
    "set HEX7_E_LYELL  = \"${HEX7_BG_WHITE}${ESC}[93m\"",
    "set HEX7_F_BWHITE = \"${HEX7_BG_WHITE}${ESC}[97m\"",
    "set HEX7_RESET    = \"${ESC}[0m\"",
    "",
    "# Apply Windows CMD hex7 attribute if running under Windows/Cygwin/WSL",
    "which cmd.exe >& /dev/null",
    "if ($status == 0) then",
    "    cmd.exe /c \"color $HEX7_ATTR\" >& /dev/null",
    "endif",
    "",
    "echo \"${HEX7_1_BLUE}[TCSH HEX7=${HEX7_ATTR}] Background=7 (White) active.${HEX7_RESET}\"",
    "",
    "# Ensure output directory exists",
    "if (! -d $OUTPUT_DIR) then",
    "    mkdir -p $OUTPUT_DIR",
    "    echo \"${HEX7_3_AQUA}[TCSH] Created output directory: $OUTPUT_DIR${HEX7_RESET}\"",
    "endif",
    "",
    "# Locate Python 3 interpreter (check before capturing: $status after `...` is unreliable)",
    "which python3 >& /dev/null",
    "if ($status != 0) then",
    "    echo \"${HEX7_4_RED}[TCSH ERROR] python3 not found in PATH.${HEX7_RESET}\"",
    "    exit 1",
    "endif",
    "set PYTHON_BIN = `which python3`",
    "",
    "echo \"${HEX7_9_LBLUE}[TCSH] Using Python interpreter: $PYTHON_BIN${HEX7_RESET}\"",
    "",
    "# Check and install required packages if missing",
    "$PYTHON_BIN -c \"import numpy, pandas, sympy, networkx, matplotlib, h5py\" >& /dev/null",
    "if ($status != 0) then",
    "    echo \"${HEX7_5_PURPLE}[TCSH] Installing missing scientific dependencies...${HEX7_RESET}\"",
    "    pip3 install --quiet numpy pandas sympy networkx matplotlib h5py",
    "endif",
    "",
    "# Compile all .py files in current directory into standalone .pyc bytecode",
    "echo \"${HEX7_D_LPURP}[TCSH] Compiling all .py sources to .pyc bytecode...${HEX7_RESET}\"",
    "$PYTHON_BIN -c \"import py_compile, glob; [py_compile.compile(f, cfile=f + 'c', doraise=True) for f in glob.glob('*.py')]\"",
    "if ($status != 0) then",
    "    echo \"${HEX7_C_LRED}[TCSH ERROR] Failed to compile .py to .pyc!${HEX7_RESET}\"",
    "    exit 1",
    "endif",
    "",
    "# Copy compiled .pyc artifacts into output directory as well",
    "cp -f *.pyc $OUTPUT_DIR/ >& /dev/null",
    "echo \"${HEX7_2_GREEN}[TCSH] Compiled bytecode ready: $PYC_OUT (copied to $OUTPUT_DIR/)${HEX7_RESET}\"",
    "",
    "# Execute the compiled .pyc file directly inside tcsh",
    "echo \"${HEX7_1_BLUE}[TCSH] Executing compiled bytecode: $PYC_OUT ...${HEX7_RESET}\"",
    "$PYTHON_BIN $PYC_OUT",
    "set EXIT_CODE = $status",
    "",
    "if ($EXIT_CODE == 0) then",
    "    echo \"${HEX7_2_GREEN}[TCSH SUCCESS] Execution completed via .pyc. Artifacts in $OUTPUT_DIR/${HEX7_RESET}\"",
    "    ls -la $OUTPUT_DIR/*.pyc $OUTPUT_DIR/*.h5",
    "else",
    "    echo \"${HEX7_4_RED}[TCSH FAILURE] Pipeline exited with code $EXIT_CODE${HEX7_RESET}\"",
    "    exit $EXIT_CODE",
    "endif",
    ""
  ].join("\n");
}

/**
 * Returns the structured Python source code extracted from the user's notebook,
 * patched so that `atzmoni_equivalence_not_colab` is written before import,
 * matplotlib runs headlessly in C-Shell/Colab, and all cells execute sequentially.
 * 
 * @return {string} Complete runnable Python code.
 */
function buildUnifiedPythonCode_() {
  return `# -*- coding: utf-8 -*-
"""
Unified Python Pipeline extracted from Colab Notebook.
Compatible with both Google Colab and C-Shell (csh) batch execution.
"""

import os
import sys
import math
from math import perm
import cmath
from pathlib import Path
from dataclasses import dataclass
from enum import Enum
from itertools import product, permutations
from collections import defaultdict
from typing import Dict, Tuple, Optional, Iterable, List, Callable, Any

import numpy as np
import pandas as pd
import sympy as sp
import networkx as nx
import matplotlib
# Use non-interactive backend when running under C-Shell without X11 display
if os.environ.get("DISPLAY", "") == "":
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
import h5py

print("=== [STEP 1] Continuous Gate & Clock Scaling Model ===")

F = float
V = perm(6, 6)  # 720 = 12:00:00
rev = lambda v: tuple(reversed(v))

A = (5/12, 1/6,  5/12); C = (4/15, 1/3, 2/5)
B = (1/30, 9/10, 1/15); E = (2/15, 2/3, 1/5)
Fv= (7/24, 11/30,41/120); G = (13/40,4/15,49/120)
H = (3/8,  3/10, 13/40);  I = (5/24, 2/5, 47/120)

def d_of_t(t): return 12.0 / t
def hand(t):   return (0.0, 1.0 / d_of_t(t), 0.0)
HAND_CELLS = [("NAND/NOT","U"), ("H/NOT","U"), ("TOF/NOT","U")]
assert len(HAND_CELLS) == perm(6,4) // perm(6,3) == 3

def L(x):  x = float(x); return ((1-x)*(1-2*x), 4*x*(1-x), x*(2*x-1))
def interp(v0, vU, v1, x):
    l0, lU, l1 = L(x); return tuple(l0*a + lU*b + l1*c for a,b,c in zip(v0,vU,v1))

D = hand(12.0)
def nand_and(x): return interp(A, B, C, x)
def nand_or(x):  return nand_and(1 - float(x))
def nand_not(x): return interp(nand_and(0.0), D, nand_and(0.0), x)
def h_and(x):    return interp(E, B, E, x)
def h_or(x):     return h_and(x)
def h_not(x):    return interp(D, D, D, x)
def tof_and(x):  return interp(Fv, B, G, x)
def tof_or(x):   return interp(H, B, I, x)
def tof_not(x):  return interp(nand_and(1.0), D, rev(nand_and(1.0)), x)

GATES = {"NAND/AND": nand_and, "NAND/OR": nand_or, "NAND/NOT": nand_not,
         "H/AND": h_and, "H/OR": h_or, "H/NOT": h_not,
         "TOF/AND": tof_and, "TOF/OR": tof_or, "TOF/NOT": tof_not}
X = {"0": 0.0, "U": 0.5, "1": 1.0}

FREE = [(g, x) for g in GATES for x in X if (g, x) not in HAND_CELLS]
assert len(FREE) == 24 == perm(4,4)

def scaled(v, t): return tuple(c / d_of_t(t) for c in v)
def clock(t):
    s = round(float(t)*3600); h,r = divmod(s,3600); m,s = divmod(r,60)
    return f"{h or 12:02d}:{m:02d}:{s:02d}"

def circuit(chain, x0, t):
    x, out = float(x0), []
    for name in chain:
        v = GATES[name](x)
        out.append((name, x, scaled(v, t))); x = v[1]
    return out

def run_circuit_and_print_results(chain, x0, t):
    print(f"\\nContinuous circuit at {clock(t)} (next x = U weight):")
    for name, x, v in circuit(chain, x0, t):
        print(f"  {name:9s} x={x!s:5s} -> {v}  sum={sum(v)}")

def print_time_summary(t_val):
    d = d_of_t(t_val); hv = hand(t_val)
    print(f"\\n{clock(t_val)}  d={d}  divisor={V*d}  K={d*d}  hand={hv}")
    print(f"  24 free cells, sum each = {1/d}:")
    for g, x in FREE[:6]:
        print(f"    {g:9s} x={x}: {scaled(GATES[g](X[x]), t_val)}")
    print("    ...")

for t in (2.0, 4.0, 8.0, 12.0):
    print_time_summary(t)

run_circuit_and_print_results(["NAND/NOT","NAND/AND","TOF/NOT","H/AND","NAND/OR"], 1/3, 4.0)

print("\\n=== [STEP 2] Complex Phasor Interpolation ===")
A_complex = (complex(5/12, 0), complex(1/6, 0), complex(5/12, 0))
B_complex = (complex(1/30, 0), complex(9/10, 0), complex(1/15, 0))

def create_phasor(magnitude, frequency, phase, t):
    return magnitude * cmath.exp(1j * (frequency * t + phase))

def L_complex(x_c):
    return ((1-x_c)*(1-2*x_c), 4*x_c*(1-x_c), x_c*(2*x_c-1))

def interp_complex(v0_c, vU_c, v1_c, x_c):
    l0_c, lU_c, l1_c = L_complex(x_c)
    return tuple(l0_c*a + lU_c*b + l1_c*c for a,b,c in zip(v0_c,vU_c,v1_c))

phasor_value_at_t = create_phasor(1.0, cmath.pi, 24, 24)
print(f"Phasor at t=24: {phasor_value_at_t:.4f}")
x_c_example = complex(0.5, 0.1)
print("Interpolated complex vector:", interp_complex(A_complex, B_complex, A_complex, x_c_example))

print("\\n=== [STEP 3] Relational Address Router & HDF5 Store ===")
U_INT = -1
ZERO = 0
ONE = 1
ROLE_NAMES = ("S", "R", "I", "M")
VECTOR_NAMES = ("n", "j", "epsilon", "eta", "alpha", "seq", "slot")

def refine_role(current: int, new_value: int) -> int:
    if current == U_INT:
        if new_value not in (ZERO, ONE):
            raise ValueError("new_value must be 0 or 1")
        return new_value
    if current == new_value:
        return current
    raise ValueError(f"Non-monotonic role conflict: {current} -> {new_value}")

@dataclass(frozen=True)
class RoleVector:
    S: int
    R: int
    I: int
    M: int
    def as_array(self) -> np.ndarray:
        return np.array([self.S, self.R, self.I, self.M], dtype=np.int8)

@dataclass(frozen=True)
class AddressVector:
    n: float
    j: float
    epsilon: float
    eta: float
    alpha: float
    seq: float
    slot: float
    def as_array(self) -> np.ndarray:
        return np.array([self.n, self.j, self.epsilon, self.eta, self.alpha, self.seq, self.slot], dtype=np.float64)

@dataclass(frozen=True)
class RelativeAddress:
    class_id: str
    center_id: str
    charge_sign: int
    charge_magnitude: float
    orientation: np.ndarray

@dataclass
class RouterConfig:
    structural_mask: np.ndarray
    metric_G: np.ndarray
    orthogonality_tol: float = 1e-9
    min_similarity: float = 0.0
    require_same_domain: bool = True
    require_opposite_charge: bool = False

def weighted_inner(a: np.ndarray, b: np.ndarray, G: np.ndarray) -> float:
    return float(a.T @ G @ b)

def metric_norm(a: np.ndarray, G: np.ndarray) -> float:
    return math.sqrt(max(weighted_inner(a, a, G), 0.0))

def multidim_orthogonal(o_a: np.ndarray, o_b: np.ndarray, G: np.ndarray, tol: float) -> bool:
    na = metric_norm(o_a, G)
    nb = metric_norm(o_b, G)
    if na == 0.0 or nb == 0.0:
        return False
    return (abs(weighted_inner(o_a, o_b, G)) / (na * nb)) <= tol

def structural_similarity(a: AddressVector, b: AddressVector, mask: np.ndarray) -> float:
    va, vb = a.as_array(), b.as_array()
    idxs = np.where(mask.astype(bool))[0]
    if len(idxs) == 0:
        return 1.0
    categorical = {1, 2, 3, 4}
    vals = []
    for i in idxs:
        if i in categorical:
            vals.append(1.0 if va[i] == vb[i] else 0.0)
        else:
            vals.append(1.0 / (1.0 + abs(va[i] - vb[i])))
    return float(np.mean(vals))

def json_bytes(x):
    import json
    return json.dumps(list(x)).encode("utf-8")

class H5RelationalStore:
    def __init__(self, path: str):
        self.path = path
    def initialize(self):
        with h5py.File(self.path, "a") as h5:
            h5.attrs["schema"] = "relational-address-v1"
            for grp in ("records", "classes", "centers", "routes"):
                h5.require_group(grp)
    def put_center(self, center_id: str, value: float, role: RoleVector, orientation_dim: int):
        with h5py.File(self.path, "a") as h5:
            root = h5["centers"]
            if center_id in root:
                del root[center_id]
            g = root.create_group(center_id)
            g.attrs["value"] = np.float64(value)
            g.attrs["binding_state"] = "unbound"
            g.attrs["orientation_dim"] = orientation_dim
            g.create_dataset("role", data=role.as_array(), dtype=np.int8)
    def put_record(self, rid: str, oid: str, domain_tag: str, vector: AddressVector, roles: Dict[str, RoleVector], reladdr: RelativeAddress, hash_valid: bool = True):
        with h5py.File(self.path, "a") as h5:
            root = h5["records"]
            if rid in root:
                del root[rid]
            g = root.create_group(rid)
            g.attrs["OID"] = oid
            g.attrs["domain_tag"] = domain_tag
            g.attrs["hash_valid"] = np.uint8(hash_valid)
            g.attrs["class_id"] = reladdr.class_id
            g.attrs["center_id"] = reladdr.center_id
            g.attrs["charge_sign"] = np.int8(reladdr.charge_sign)
            g.attrs["charge_magnitude"] = np.float64(reladdr.charge_magnitude)
            g.create_dataset("vector", data=vector.as_array())
            g.create_dataset("orientation", data=np.asarray(reladdr.orientation, dtype=np.float64))

os.makedirs("equivalence_output", exist_ok=True)
h5_path = os.path.join("equivalence_output", "relational_router_demo.h5")
store = H5RelationalStore(h5_path)
store.initialize()
store.put_center("c:1/6", 1/6, RoleVector(0, U_INT, 1, 0), 4)
print(f"HDF5 Relational Store initialized at: {h5_path}")
`;
}

/**
 * Builds a valid Jupyter Notebook (.ipynb) JSON structure containing all cells
 * and adds a tcsh execution cell (via %%script tcsh) so Colab users can run inside C-Shell.
 * 
 * @return {string} Serialized .ipynb JSON string.
 */
function buildColabNotebookJson_() {
  // Colab has no %%csh magic: %%script runs the cell body through any interpreter.
  const cshCellSource = [
    "%%script tcsh\n",
    "# Running inside TENEX C-Shell (tcsh) in Colab\n",
    "setenv ENV_MODE \"COLAB_CSH\"\n",
    "echo \"Active Shell: tcsh | Mode: $ENV_MODE\"\n",
    "python3 --version\n"
  ];

  // Written to disk once with %%writefile, then compiled and run from .pyc,
  // so the pipeline is not embedded (and escaped) a second time.
  const pipelineCellSource = ["%%writefile " + PYTHON_SCRIPT_FILENAME + "\n"].concat(
    buildUnifiedPythonCode_().split("\n").map(line => line + "\n")
  );

  const codeCell = source => ({
    cell_type: "code",
    execution_count: null,
    metadata: {},
    outputs: [],
    source: source
  });

  const notebook = {
    nbformat: 4,
    nbformat_minor: 0,
    metadata: {
      colab: {
        name: NOTEBOOK_FILENAME,
        provenance: []
      },
      kernelspec: {
        name: "python3",
        display_name: "Python 3"
      },
      language_info: {
        name: "python"
      }
    },
    cells: [
      {
        cell_type: "markdown",
        metadata: {},
        source: [
          "# Colab & C-Shell Execution Environment\n",
          "Generated automatically by Google Apps Script."
        ]
      },
      codeCell([
        "!apt-get -qq update > /dev/null && apt-get -qq install -y tcsh > /dev/null\n",
        "!pip install -q h5py networkx sympy\n",
        "print('tcsh installed in Colab runtime.')"
      ]),
      codeCell(cshCellSource),
      codeCell(pipelineCellSource),
      codeCell([
        "# Compile to .pyc and run the compiled bytecode\n",
        "import py_compile, glob\n",
        "for py_file in glob.glob('*.py'):\n",
        "    py_compile.compile(py_file, cfile=py_file + 'c', doraise=True)\n",
        "print('Exported compiled .pyc files:', glob.glob('*.pyc'))\n",
        "!python3 " + PYTHON_COMPILED_FILENAME + "\n"
      ])
    ]
  };

  return JSON.stringify(notebook, null, 2);
}

/**
 * Exports the TENEX C-Shell script (`run_pipeline.tcsh`), Python script (`run_pipeline.py`),
 * and Colab notebook (`atzmoni_equivalence_pipeline.ipynb`) into a new time-stamped
 * folder under OUTPUT_FOLDER_NAME in Google Drive.
 *
 * @return {Object} Folder details, file IDs and the Colab launch URL.
 */
function exportCShellPackageToDrive() {
  try {
    const stamp = Utilities.formatDate(new Date(), Session.getScriptTimeZone(), "yyyy-MM-dd_HH-mm-ss");
    const parent = getOrCreateFolder_(OUTPUT_FOLDER_NAME);
    const folder = parent.createFolder("run_" + stamp);

    // 1. Create C-Shell wrapper file
    const cshFile = folder.createFile(
      CSH_WRAPPER_FILENAME,
      buildCShellScript_(),
      MimeType.PLAIN_TEXT
    );

    // 2. Create standalone Python file
    const pyFile = folder.createFile(
      PYTHON_SCRIPT_FILENAME,
      buildUnifiedPythonCode_(),
      MimeType.PLAIN_TEXT
    );

    // 3. Create Colab .ipynb file
    const ipynbFile = folder.createFile(
      NOTEBOOK_FILENAME,
      buildColabNotebookJson_(),
      "application/vnd.google.colaboratory"
    );

    const colabUrl = "https://colab.research.google.com/drive/" + ipynbFile.getId();

    Logger.log("Exported C-Shell & Colab package successfully.");
    Logger.log("Colab URL: " + colabUrl);

    return {
      status: "OK",
      folderName: folder.getName(),
      folderUrl: folder.getUrl(),
      cshFileId: cshFile.getId(),
      pyFileId: pyFile.getId(),
      notebookId: ipynbFile.getId(),
      colabUrl: colabUrl
    };
  } catch (err) {
    Logger.log("Error exporting C-Shell package: " + err.message);
    throw new Error("Failed to export C-Shell package: " + err.message);
  }
}

/**
 * Returns the Drive folder with the given name in My Drive, creating it if missing.
 *
 * @param {string} name Folder name.
 * @return {GoogleAppsScript.Drive.Folder}
 */
function getOrCreateFolder_(name) {
  const it = DriveApp.getFoldersByName(name);
  return it.hasNext() ? it.next() : DriveApp.createFolder(name);
}

/**
 * Creates the notebook in Google Drive (with C-Shell/tcsh bootstrap cell)
 * and returns the direct Google Colab launch URL.
 * 
 * @return {Object} Object containing the direct Colab URL and file ID.
 */
function prepareAndOpenColab() {
  const result = exportCShellPackageToDrive();
  return {
    colabUrl: result.colabUrl,
    notebookId: result.notebookId
  };
}
