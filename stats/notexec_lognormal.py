# Python 3.12+ | standard library only
# Build: python -c "import py_compile; py_compile.compile('notexec_lognormal.py', cfile='notexec_lognormal.pyc', doraise=True)"
# Run:   python notexec_lognormal.pyc
# A .pyc file is CPython bytecode; build it with the Python version used to run it.
import math
import random
from statistics import NormalDist

HEX_BYTES = bytes.fromhex('4E 4F 54 45 58 45 43 01')
ROOTS = (
    ('פתח', 488, 3.0), ('חזר', 215, 3.0),
    ('זוג', 16, 3.0), ('בדל', 36, 3.0),
    ('שלל', 360, 3.0), ('צרף', 370, 3.5),
    ('הפך', 105, 3.5), ('בדק', 106, 3.0),
    ('סים', 110, 3.5),
)

def fit_lognormal(data=HEX_BYTES):
    if not data or any(x <= 0 for x in data):
        raise ValueError('Lognormal fit requires positive byte values')
    logs = [math.log(x) for x in data]
    mu = sum(logs) / len(logs)
    sigma = math.sqrt(sum((x - mu)**2 for x in logs) / len(logs))
    if sigma <= 0:
        raise ValueError('Lognormal fit requires nonzero log variance')
    return mu, sigma

MU, SIGMA = fit_lognormal()

def pdf(x, mu=MU, sigma=SIGMA):
    if x <= 0:
        return 0.0
    z = (math.log(x) - mu) / sigma
    return math.exp(-z*z/2) / (x * sigma * math.sqrt(2*math.pi))

def cdf(x, mu=MU, sigma=SIGMA):
    if x <= 0:
        return 0.0
    return 0.5 * (1 + math.erf((math.log(x) - mu) / (sigma * math.sqrt(2))))

def quantile(p, mu=MU, sigma=SIGMA):
    if not 0 < p < 1:
        raise ValueError('Quantile probability must be between 0 and 1')
    return math.exp(mu + sigma * NormalDist().inv_cdf(p))

def sample(n=8, seed=42):
    rng = random.Random(seed)
    return [rng.lognormvariate(MU, SIGMA) for _ in range(n)]

def discrete_weights(data=HEX_BYTES):
    likelihoods = [pdf(x) for x in data]
    total = sum(likelihoods)
    return [x / total for x in likelihoods]

def main():
    weights = discrete_weights()
    print(f'LOGNORMAL PYC | log-mu={MU:.6f} | log-sigma={SIGMA:.6f}')
    for index, (value, p) in enumerate(zip(HEX_BYTES, weights), start=1):
        print(f'{index}: 0x{value:02X} = {value:3d} | P={p:.8f} | CDF={cdf(value):.8f}')
    print(f'P50={quantile(0.5):.6f}, P95={quantile(0.95):.6f}')
    print('BYTE_SUM=', sum(HEX_BYTES))
    print('DIFF_SUM=', HEX_BYTES[-1] - HEX_BYTES[0])
    print('LSB=', ''.join(str(x & 1) for x in HEX_BYTES))
    for root, gematria, radix in ROOTS:
        print(f'ROOT={root} GEMATRIA={gematria} RADIX={radix}')
    print('ROOT_SUM=', sum(g for _, g, _ in ROOTS))
    print('RADIX_TOTAL=', sum(r for _, _, r in ROOTS))

if __name__ == '__main__':
    main()
