// chnk-handshake check, in Zig 0.14: wire on stdin, the same ACK/NAK line and exit as the bash checker.
// The law stays the owner's chnk_accum.sh (CHNK_LAW, default ./chnk_accum.sh).
const std = @import("std");
const SPECTRAL_MIN: usize = 300;

fn knot(a: u8) u8 {
        return switch (a) {
                'T' => 'F',
                'F' => 'T',
                else => 'U',
        };
}

fn kxor(a: u8, b: u8) u8 {
        if (a == 'U' or b == 'U') return 'U';
        return if (a != b) 'T' else 'F';
}

fn kand(a: u8, b: u8) u8 {
        if (a == 'F' or b == 'F') return 'F';
        if (a == 'T' and b == 'T') return 'T';
        return 'U';
}

pub fn main() !u8 {
        var gpa = std.heap.GeneralPurposeAllocator(.{}){};
        defer _ = gpa.deinit();
        const a = gpa.allocator();
        const out = std.io.getStdOut().writer();
        const all = try std.io.getStdIn().readToEndAlloc(a, 1 << 26);
        defer a.free(all);
        const nl = std.mem.indexOfScalar(u8, all, '\n') orelse {
                try out.writeAll("NAK chnk/1 - -\n");
                return 3;
        };
        var it = std.mem.tokenizeScalar(u8, all[0..nl], ' ');
        const hello = it.next() orelse "";
        const proto = it.next() orelse "";
        const said = it.next() orelse "";
        if (!std.mem.eql(u8, hello, "HELLO") or !std.mem.eql(u8, proto, "chnk/1")) {
                try out.writeAll("NAK chnk/1 - -\n");
                return 3;
        }
        const body = all[nl + 1 ..];
        const got = body.len;
        var buf: [32]u8 = undefined;
        if (!std.mem.eql(u8, said, try std.fmt.bufPrint(&buf, "{d}", .{got}))) {
                try out.print("NAK chnk/1 {s} {d}\n", .{ said, got });
                return 3;
        }
        const law = std.posix.getenv("CHNK_LAW") orelse "./chnk_accum.sh";
        var ch = std.process.Child.init(&.{ "sh", law }, a);
        ch.stdin_behavior = .Pipe;
        ch.stdout_behavior = .Pipe;
        try ch.spawn();
        try ch.stdin.?.writeAll(body);
        ch.stdin.?.close();
        ch.stdin = null;
        const lawout = try ch.stdout.?.reader().readAllAlloc(a, 1 << 20);
        defer a.free(lawout);
        const st: u8 = switch (try ch.wait()) {
                .Exited => |c| c,
                else => 1,
        };
        var recs: []const u8 = "-";
        var lines = std.mem.splitScalar(u8, lawout, '\n');
        while (lines.next()) |l| {
                if (!std.mem.startsWith(u8, l, "LAW ")) continue;
                if (std.mem.indexOf(u8, l, " records=")) |i| recs = l[i + 9 ..];
        }
        const k: u8 = switch (st) {
                0 => 'T',
                125 => 'F',
                else => 'U',
        };
        const sp: u8 = if (got >= SPECTRAL_MIN) 'T' else 'F';
        const nand = knot(kand(k, sp)); // SUCCESS = NAND(RESULT, SPECTRAL)
        try out.print("ACK chnk/1 {d} {s} {d} {c} {c} {c} {c} {c}\n", .{ got, recs, st, k, sp, nand, knot(nand), knot(kxor(k, sp)) });
        return st;
}
