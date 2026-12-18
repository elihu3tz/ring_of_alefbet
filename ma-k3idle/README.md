# Ring of MA: K3IDLE projection draft
Intended target: elihu3tz/ring-of-ma, @elihu3tz. No repository changes or runtime installation.

Run with the unmodified complete netlist and an independently confirmed count of X instances:
```sh
python3 ma_k3idle.py embedded.netlist --expect-slots N
python3 -m unittest -v
```

The output pins the original bytes with SHA-256 and retains instance order, output names and labels.
The modeled result uses the equations in the provided excerpt, not a simulation. It does not
certify the subcircuit body in another input file. Every observed value remains U; nothing
emits or dispatches a wake event. Only bind the projection to MA after validating the complete
mapping and checking that the subcircuit equations match. The tool does not load any libraries.
