#!/usr/bin/env python3
"""The NAND ring, anchored to whole UTC seconds, with the same difference taken in JAX.

in(s) = T when s - ANCHOR is even, else F;  out = NOT(in).  The state depends only on the
UTC second, so a run that stops and starts again continues at the right place.
Per tick: utc = this second minus the last one; jax = the same difference as int32 on the
device; jax_f32 = the difference of the raw epoch seconds in float32, which cannot hold them.
Usage: ring_utc.py [seconds]   (no argument: no time limit)
"""
import sys, time
import jax, jax.numpy as jnp

ANCHOR = 1798166080                      # 2026-12-25T02:34:40Z, the start of the unlimited ring
diff = jax.jit(lambda now, last: now - last)


def second():
    """Sleep to the next whole UTC second and return it."""
    goal = int(time.time()) + 1
    while (left := goal - time.time()) > 0:
        time.sleep(left)
    return int(time.time())


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    print(f"CHNK|ring|anchor={ANCHOR}|jax={jax.__version__}|device={jax.devices()[0]}", flush=True)
    diff(jnp.int32(1), jnp.int32(0)); diff(jnp.float32(1), jnp.float32(0))   # compile first
    last, count = second(), 0
    while limit is None or count < limit:
        s = second()
        if s <= last:
            continue                     # the clock was set back: wait for a new second
        n, utc = s - ANCHOR, s - last
        j = int(diff(jnp.int32(n), jnp.int32(last - ANCHOR)))
        f = float(diff(jnp.float32(s), jnp.float32(last)))
        a, b = ("T", "F") if n % 2 == 0 else ("F", "T")
        stamp = time.strftime("%FT%TZ", time.gmtime(s))
        print(f"CHNK|ring|{stamp}|tick={n}|in={a}|out={b}|utc={utc}|jax={j}|jax_f32={f:g}|{'T' if utc == j else 'F'}", flush=True)
        last, count = s, count + 1


if __name__ == "__main__":
    main()
