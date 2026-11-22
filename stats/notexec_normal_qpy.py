# Python 3.12+ | pip install qiskit numpy
# Creates a real Qiskit .qpy binary (not a Python source file).
# Run: python notexec_normal_qpy.py
from pathlib import Path
from math import ceil, log2
import numpy as np
from qiskit import QuantumCircuit, qpy
from qiskit.circuit.library import StatePreparation
from qiskit.quantum_info import Statevector

HEX_BYTES = bytes.fromhex('4E 4F 54 45 58 45 43 01')
ROOTS = (
    ('פתח', 488, 3.0), ('חזר', 215, 3.0),
    ('זוג', 16, 3.0), ('בדל', 36, 3.0),
    ('שלל', 360, 3.0), ('צרף', 370, 3.5),
    ('הפך', 105, 3.5), ('בדק', 106, 3.0),
    ('סים', 110, 3.5),
)

def build_normal_qpy(path='notexec_normal.qpy'):
    values = np.frombuffer(HEX_BYTES, dtype=np.uint8).astype(float)
    mu = float(np.mean(values))
    sigma = float(np.std(values, ddof=0))
    if sigma <= 0:
        raise ValueError('Normal fit requires nonzero variance')

    # A discrete probability for each original byte position.
    logits = -0.5 * ((values - mu) / sigma) ** 2
    weights = np.exp(logits - logits.max())
    probabilities = weights / weights.sum()
    amplitudes = np.sqrt(probabilities)

    qubit_count = ceil(log2(len(values)))
    vector_length = 1 << qubit_count
    if len(amplitudes) < vector_length:
        amplitudes = np.pad(amplitudes, (0, vector_length - len(amplitudes)))

    circuit = QuantumCircuit(qubit_count, name='NOTEXEC_NORMAL')
    circuit.append(StatePreparation(amplitudes), range(qubit_count))
    circuit.metadata = {
        'hex': HEX_BYTES.hex(' ').upper(),
        'distribution': 'normal_discrete_on_byte_positions',
        'mean': mu,
        'sigma_population': sigma,
        'probabilities': probabilities.tolist(),
        'byte_sum': int(sum(HEX_BYTES)),
        'diff_sum': int(HEX_BYTES[-1] - HEX_BYTES[0]),
        'lsb_sequence': ''.join(str(x & 1) for x in HEX_BYTES),
        'semantic_root_gematria_sum': sum(v for _, v, _ in ROOTS),
        'semantic_radix_total': sum(r for _, _, r in ROOTS),
    }

    with Path(path).open('wb') as handle:
        qpy.dump(circuit, handle)

    with Path(path).open('rb') as handle:
        loaded = qpy.load(handle)[0]
    measured_probabilities = np.abs(Statevector.from_instruction(loaded).data)**2
    assert np.allclose(measured_probabilities[:len(values)], probabilities, atol=1e-10)

    print(f'QPY: {path} | mean={mu:.6f} | sigma={sigma:.6f}')
    for index, (value, p) in enumerate(zip(HEX_BYTES, probabilities), start=1):
        print(f'{index}: 0x{value:02X} = {value:3d} | P={p:.8f}')
    print('BYTE_SUM=535, DIFF_SUM=-77, LSB=01010111')
    print('ROOT_SUM=1806, RADIX_TOTAL=28.5')
    return circuit

if __name__ == '__main__':
    build_normal_qpy()
