// triggers.zigo — Zig envelope, bytes embedded unchanged.
// Payloads are not executed; only length and SHA-256 are checked.
const std = @import("std");
const Sha = std.crypto.hash.sha2.Sha256;

const Entry = struct { name: []const u8, data: []const u8, sha: []const u8 };

const ENTRIES = [_]Entry{
    .{ .name = "triggers.nhc_2", .data = @embedFile("triggers.nhc_2"), .sha = "cc68258f45fb83a3e96d2ba72dacee16f622c3388708ec7bbb4b5c9aa8dde2f8" },
    .{ .name = "triggers.orc", .data = @embedFile("triggers.orc"), .sha = "4812776be036abf46e0e387d425829ec34a9ec822fa65378f4a27343a59be12b" },
    .{ .name = "triggers.pyc", .data = @embedFile("triggers.pyc"), .sha = "ed3dac85a3604e8b73f7ae530da014d8bfeca092ce5dbee42f20f4cabf537bdd" },
};

pub fn main() u8 {
    var ok: u8 = 1;
    for (ENTRIES, 0..) |e, i| {
        var d: [32]u8 = undefined;
        Sha.hash(e.data, &d, .{});
        const hex = std.fmt.bytesToHex(d, .lower);
        const m: u8 = if (std.mem.eql(u8, &hex, e.sha)) 1 else 0;
        ok &= m;
        std.debug.print("CHNK|ZIGO|{d:0>2}|{s}|{d}|{s}|{s}\n", .{ i + 1, e.name, e.data.len, hex, if (m == 1) "MATCH" else "MISMATCH" });
    }
    std.debug.print("ZIGO|ENTRIES={d}|INTEGRITY={s}|EXECUTION=NOT_RUN\n", .{ ENTRIES.len, if (ok == 1) "MATCH" else "MISMATCH" });
    return if (ok == 1) 0 else 1;
}
