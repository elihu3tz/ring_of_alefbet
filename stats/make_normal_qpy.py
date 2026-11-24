"""stats/make_normal_qpy.py -- Normal distribution as a Qiskit circuit, serialized to normal.qpy.

Data: the 8 NOTEXEC bytes of notexec_nasm.asm  (4E 4F 54 45 58 45 43 01 = 78 79 84 69 88 69 67 1).
mu, sigma = mean and population std of the bytes. The real line [mu-3sigma, mu+3sigma] is cut into
2**N_QUBITS bins; the probability of bin i is Phi(b_{i+1}) - Phi(b_i), renormalised over the window.
The circuit prepares sum_i sqrt(p_i)|i>, so measuring it samples the discretised normal.

Build:  python stats/make_normal_qpy.py         (needs: pip install qiskit)
Load:   from qiskit import qpy; qc = qpy.load(open('stats/normal.qpy','rb'))[0]
"""
import math, os
from qiskit import QuantumCircuit, qpy
from qiskit.circuit.library import StatePreparation
from qiskit.quantum_info import Statevector

HEX_BYTES = [0x4E, 0x4F, 0x54, 0x45, 0x58, 0x45, 0x43, 0x01]
N_QUBITS = 3                       # 2**3 = 8 bins, one per byte (BYTE_COUNT 8)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'normal.qpy')


def phi(x, mu, sigma):
    """Normal CDF."""
    return 0.5 * (1.0 + math.erf((x - mu) / (sigma * math.sqrt(2.0))))


def normal_bins(mu, sigma, n):
    lo, hi = mu - 3 * sigma, mu + 3 * sigma
    edges = [lo + (hi - lo) * i / n for i in range(n + 1)]
    p = [phi(edges[i + 1], mu, sigma) - phi(edges[i], mu, sigma) for i in range(n)]
    s = sum(p)
    return edges, [x / s for x in p]


def build():
    mu = sum(HEX_BYTES) / len(HEX_BYTES)
    sigma = math.sqrt(sum((x - mu) ** 2 for x in HEX_BYTES) / len(HEX_BYTES))
    edges, probs = normal_bins(mu, sigma, 2 ** N_QUBITS)
    qc = QuantumCircuit(N_QUBITS, N_QUBITS, name='normal_notexec')
    qc.append(StatePreparation([math.sqrt(p) for p in probs], label='N(mu,sigma)'), range(N_QUBITS))
    qc.barrier()
    qc.measure(range(N_QUBITS), range(N_QUBITS))
    qc.metadata = {'distribution': 'normal', 'source_bytes': HEX_BYTES, 'mu': mu, 'sigma': sigma,
                   'window': '[mu-3sigma, mu+3sigma]', 'edges': edges, 'probs': probs}
    return qc


def main():
    qc = build()
    with open(OUT, 'wb') as f:
        qpy.dump(qc, f)
    with open(OUT, 'rb') as f:                       # round-trip check
        back = qpy.load(f)[0]
    m = back.metadata
    sv = Statevector(back.remove_final_measurements(inplace=False)).probabilities()
    err = max(abs(a - b) for a, b in zip(sv, m['probs']))
    print(f"NORMAL  mu={m['mu']:.4f}  sigma={m['sigma']:.4f}  bins={len(m['probs'])}")
    for i, p in enumerate(m['probs']):
        print(f"  |{i:0{N_QUBITS}b}>  [{m['edges'][i]:8.3f},{m['edges'][i+1]:8.3f})  p={p:.6f}  qpy={sv[i]:.6f}")
    print(f"max |p - statevector| = {err:.2e}  ->  {'OK' if err < 1e-9 else 'FAIL'}")
    print(f"written {OUT}")


if __name__ == '__main__':
    main()
