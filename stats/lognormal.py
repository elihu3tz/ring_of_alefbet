"""stats/lognormal.py -- source of lognormal.pyc (Log-normal distribution, stdlib only).

Data: the 8 NOTEXEC bytes (78 79 84 69 88 69 67 1). X is log-normal when ln X ~ N(mu, sigma):
mu, sigma = mean and population std of ln(byte).
    pdf(x) = exp(-(ln x - mu)^2 / (2 sigma^2)) / (x sigma sqrt(2 pi))      x > 0
    cdf(x) = Phi((ln x - mu) / sigma)
    mean = e^(mu + sigma^2/2), median = e^mu, mode = e^(mu - sigma^2), var = (e^(sigma^2) - 1) e^(2mu + sigma^2)
Sampling: Box-Muller z ~ N(0,1), x = e^(mu + sigma z); checked against the closed forms.

Build:  python -c "import py_compile; py_compile.compile('stats/lognormal.py', cfile='stats/lognormal.pyc')"
Run:    python stats/lognormal.pyc     (same Python minor version as the build: 3.13)
"""
import math, random

HEX_BYTES = [0x4E, 0x4F, 0x54, 0x45, 0x58, 0x45, 0x43, 0x01]


def fit(data):
    logs = [math.log(x) for x in data]
    mu = sum(logs) / len(logs)
    sigma = math.sqrt(sum((l - mu) ** 2 for l in logs) / len(logs))
    return mu, sigma


def pdf(x, mu, sigma):
    if x <= 0:
        return 0.0
    return math.exp(-(math.log(x) - mu) ** 2 / (2 * sigma ** 2)) / (x * sigma * math.sqrt(2 * math.pi))


def cdf(x, mu, sigma):
    if x <= 0:
        return 0.0
    return 0.5 * (1 + math.erf((math.log(x) - mu) / (sigma * math.sqrt(2))))


def box_muller(rng):
    u1, u2 = 1.0 - rng.random(), rng.random()          # u1 in (0,1]
    return math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)


def sample(mu, sigma, n, seed=0x4E4F5445):            # seed = "NOTE"
    rng = random.Random(seed)
    return [math.exp(mu + sigma * box_muller(rng)) for _ in range(n)]


def main():
    mu, sigma = fit(HEX_BYTES)
    s2 = sigma ** 2
    mean, median, mode = math.exp(mu + s2 / 2), math.exp(mu), math.exp(mu - s2)
    var = (math.exp(s2) - 1) * math.exp(2 * mu + s2)
    print(f"LOG-NORMAL  ln X ~ N(mu={mu:.6f}, sigma={sigma:.6f})")
    print(f"  mean={mean:.4f}  median={median:.4f}  mode={mode:.6f}  std={math.sqrt(var):.4f}")
    print("  byte  HEX   pdf          cdf")
    for b in HEX_BYTES:
        print(f"  {b:4d}  0x{b:02X}  {pdf(b, mu, sigma):.6e}  {cdf(b, mu, sigma):.6f}")
    n = 200000
    xs = sample(mu, sigma, n)
    ls = [math.log(x) for x in xs]
    smu = sum(ls) / n
    ssig = math.sqrt(sum((l - smu) ** 2 for l in ls) / n)
    smed = sorted(xs)[n // 2]
    ok = abs(smu - mu) < 0.02 and abs(ssig - sigma) / sigma < 0.02 and abs(smed - median) / median < 0.05
    print(f"  samples={n}  ln-mean={smu:.6f}  ln-std={ssig:.6f}  median={smed:.4f}  ->  {'OK' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
