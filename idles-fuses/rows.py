"""The rows of every station: the 56 pinned ones of fuse_machine_tpu.py, unchanged, then one .mos for each new station.
The new stations are the 8 lines "fuses=none" of idles-fuses.cells. tmp, ה, ז have a MOS1 that names their own session;
י, צ, ק, ו have the letter frame of out/icq/mos27. n has std/anchors/n.mos, the anchor that identity/wave.cells (branch n) names for it: MOS1, n, blob e69de29.
Which .mos belongs to a new station is a reading, U. T means bytes identical to the pinned blob, as for the 56."""
import fuse_machine_tpu as m
NEW = [dict(index=i, station=s, commit=c, path=p, blob=b, bytes=n) for i, s, c, p, b, n in [
    (56, "י", "6fdf14c603dfaa5c9f8fb61bf1c3ab10f9091c5b", "out/icq/mos27/E9-י.mos", "765dd27d722666bfa6670981adac6e4dbd8a092f", 793),
    (57, "tmp", "a6940bc87dd0a7ccc100d88be56c7fff368c8d1f", "tmp/tmp.mos", "87c4bdbafdfba7cfd8d40fcda1752b483d71cad8", 123),
    (58, "צ", "6fdf14c603dfaa5c9f8fb61bf1c3ab10f9091c5b", "out/icq/mos27/F6-צ.mos", "2dd3e135053429139864cc3ac05e69a238faff52", 552),
    (59, "ק", "6fdf14c603dfaa5c9f8fb61bf1c3ab10f9091c5b", "out/icq/mos27/F7-ק.mos", "1b578cf395e4d3083c4a1965819f2bbdce88cf1d", 850),
    (60, "ה", "41557b067995f0eb3a5474c75140b2e83b40afac", "std/anchors/ה.mos", "bbf45254697f280bf29525a7f01cb9e140b20260", 135),
    (61, "ז", "4369bcf17eb720f5870ea6610e2fe441bb7b3dc5", "ז.mos", "d2ea761f6e56af5ebc80f6c58cccf1a6189c0768", 134),
    (62, "ו", "6fdf14c603dfaa5c9f8fb61bf1c3ab10f9091c5b", "out/icq/mos27/E5-ו.mos", "02548111e38298a998c953bcef122e80f6c0a557", 552),
    (63, "n", "e28a873197130d08bc4c09693d51ca8c8673c946", "std/anchors/n.mos", "b0ec0b0e93c447e606d99c7033d96f8fbb802b15", 45),
]]
ROWS = [dict(r, station=r["path"].split("/")[0]) for r in m.ROW] + NEW
STATIONS = list(dict.fromkeys(r["station"] for r in ROWS))
