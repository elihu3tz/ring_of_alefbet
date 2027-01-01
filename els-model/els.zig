// els.zig: the Zig side of @els. Owner, 2026-12-29 03:09Z: "שניהם מיוצגים טוב בזיג כי הוא u8 ולא utf-8"
// Zig 0.14.1, the version of .github/workflows/jl-core.yml. The files are read as []const u8 (Bytes, as in mount-1223/mount.zig): no text decoding anywhere.
// It reads C.marshal (log(s)) and F.pyc (F = e^s-log(s)) and gives e^s back, compared bit for bit with E.marshal of els.cpp.
// F.ymlc, the boundary (03:13Z, 03:15Z: "לשמור על בסיס 64 כשהels בבסיס 85"), holds the same F in base 85: read here from its u8 and compared with F.pyc.
//   els_zig <dir>     exit 0 all as expected, 125 otherwise
const std = @import("std");
const Bytes = []const u8;
const N = 1440;
const Bad = error{NotTheExpectedMarshal};
const Z = struct { re: f64, im: f64 };

const Reader = struct {
    b: Bytes,
    i: usize = 0,
    fn r8(r: *Reader) Bad!u8 {
        if (r.i >= r.b.len) return Bad.NotTheExpectedMarshal;
        r.i += 1;
        return r.b[r.i - 1];
    }
    fn take(r: *Reader, n: usize) Bad!Bytes {
        if (n > r.b.len - r.i) return Bad.NotTheExpectedMarshal;
        r.i += n;
        return r.b[r.i - n .. r.i];
    }
    fn r32(r: *Reader) Bad!u32 {
        return std.mem.readInt(u32, (try r.take(4))[0..4], .little);
    }
    fn f(r: *Reader) Bad!f64 {
        return @bitCast(std.mem.readInt(u64, (try r.take(8))[0..8], .little));
    }
    fn want(r: *Reader, t: u8) Bad!void {
        if (try r.r8() != t) return Bad.NotTheExpectedMarshal;
    }
    fn tuple(r: *Reader, n: u32) Bad!void {
        try r.want('(');
        if (try r.r32() != n) return Bad.NotTheExpectedMarshal;
    }
    fn int(r: *Reader, v: u32) Bad!void {
        try r.want('i');
        if (try r.r32() != v) return Bad.NotTheExpectedMarshal;
    }
    fn z(r: *Reader) Bad!Z {
        try r.want('y');
        const re = try r.f();
        return .{ .re = re, .im = try r.f() };
    }
    fn end(r: *Reader) Bad!void {
        if (r.i != r.b.len) return Bad.NotTheExpectedMarshal;
    }
    // one object of a .pyc of Python 3.13
    fn any(r: *Reader, depth: u8) Bad!void {
        if (depth > 20) return Bad.NotTheExpectedMarshal;
        switch (try r.r8() & 0x7f) {
            'N', 'T', 'F', '.', 'S', '0' => {},
            'i', 'r' => _ = try r.take(4),
            'g' => _ = try r.take(8),
            'y' => _ = try r.take(16),
            's', 't', 'u', 'a', 'A' => _ = try r.take(try r.r32()),
            'z', 'Z' => _ = try r.take(try r.r8()),
            ')' => for (0..try r.r8()) |_| try r.any(depth + 1),
            '(' => for (0..try r.r32()) |_| try r.any(depth + 1),
            else => return Bad.NotTheExpectedMarshal,
        }
    }
};

// F.pyc: a header of 16 bytes, then the code object; F is its one bytes constant
fn pycF(b: Bytes) Bad!Bytes {
    if (b.len < 16 or !std.mem.eql(u8, b[0..8], &[_]u8{ 0xf3, 0x0d, 0x0d, 0x0a, 3, 0, 0, 0 })) return Bad.NotTheExpectedMarshal;
    var r = Reader{ .b = b, .i = 16 };
    if (try r.r8() & 0x7f != 'c') return Bad.NotTheExpectedMarshal;
    _ = try r.take(20);
    try r.any(0);
    const n: usize = switch (try r.r8() & 0x7f) {
        ')' => try r.r8(),
        '(' => try r.r32(),
        else => return Bad.NotTheExpectedMarshal,
    };
    var out: ?Bytes = null;
    for (0..n) |_| {
        if (out == null and r.i < b.len and b[r.i] & 0x7f == 's') {
            _ = try r.r8();
            out = try r.take(try r.r32());
        } else try r.any(0);
    }
    for (0..6) |_| try r.any(0);
    _ = try r.take(4);
    try r.any(0);
    try r.any(0);
    try r.end();
    return out orelse Bad.NotTheExpectedMarshal;
}

// the F bytes inside F.ymlc: the lines under "F: |", 4 bytes in 5 digits, the alphabet of ring-map base85.asm
const alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&()*+-;<=>?@^_`{|}~";
fn ymlcF(a: std.mem.Allocator, b: Bytes) !Bytes {
    const at = std.mem.indexOf(u8, b, "\nF: |\n") orelse return Bad.NotTheExpectedMarshal;
    var out = std.ArrayList(u8).init(a);
    var v: u64 = 0;
    var n: usize = 0;
    var lines = std.mem.splitScalar(u8, b[at + 6 ..], '\n');
    while (lines.next()) |l| {
        if (!std.mem.startsWith(u8, l, "  ")) break;
        for (l[2..]) |c| {
            v = v * 85 + (std.mem.indexOfScalar(u8, alphabet, c) orelse return Bad.NotTheExpectedMarshal);
            n += 1;
            if (n == 5) {
                const w = std.math.cast(u32, v) orelse return Bad.NotTheExpectedMarshal; // 85^5 > 2^32: a code past 2^32 has no value
                try out.writer().writeInt(u32, w, .big);
                v = 0;
                n = 0;
            }
        }
    }
    if (n == 1) return Bad.NotTheExpectedMarshal;
    if (n > 0) {
        for (n..5) |_| v = v * 85 + 84;
        var w: [4]u8 = undefined;
        std.mem.writeInt(u32, &w, std.math.cast(u32, v) orelse return Bad.NotTheExpectedMarshal, .big);
        try out.appendSlice(w[0 .. n - 1]);
    }
    return out.items;
}

fn same(a: f64, b: f64) bool {
    return @as(u64, @bitCast(a)) == @as(u64, @bitCast(b));
}
fn back(L: f64, hi: f64, lo: f64) f64 {
    const t = L + hi;
    const u = t - L;
    const e = (L - (t - u)) + (hi - u);
    return t + (e + lo);
}
fn whole(E: f64, L: f64, hi: f64, lo: f64) bool { // E-L = hi+lo, and nothing beside it
    const h = E - L;
    const t = h - E;
    return same(h, hi) and same((E - (h - t)) - (L + t), lo);
}

const Counts = struct { back: usize = 0, whole: usize = 0, own_exp: usize = 0, own_log: usize = 0 };

fn @"@els"(c: Bytes, @"#F": Bytes, e: Bytes) Bad!Counts {
    var rc = Reader{ .b = c };
    var rf = Reader{ .b = @"#F" };
    var re = Reader{ .b = e };
    try rc.tuple(N);
    try rf.tuple(N);
    try re.tuple(N);
    var n = Counts{};
    for (1..N + 1) |k| {
        try rc.tuple(3);
        try rc.int(@intCast(k));
        try rc.int(N);
        const L = try rc.z();
        try rf.tuple(2);
        const hi = try rf.z();
        const lo = try rf.z();
        const E = try re.z();
        const r = Z{ .re = back(L.re, hi.re, lo.re), .im = back(L.im, hi.im, lo.im) };
        if (same(r.re, E.re) and same(r.im, E.im)) n.back += 1;
        if (whole(r.re, L.re, hi.re, lo.re) and whole(r.im, L.im, hi.im, lo.im)) n.whole += 1;
        // Zig's own functions, beside the ones the bytes were written with
        const x: f64 = @as(f64, std.math.pi) * @as(f64, @floatFromInt(k)) / N;
        if (same(@cos(x), E.re) and same(@sin(x), E.im)) n.own_exp += 1;
        if (same(@log(x), L.re) and same(@as(f64, std.math.pi) / 2, L.im)) n.own_log += 1;
    }
    try rc.end();
    try rf.end();
    try re.end();
    return n;
}

pub fn main() !u8 {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const a = arena.allocator();
    const args = try std.process.argsAlloc(a);
    if (args.len < 2) return 2;
    var dir = try std.fs.cwd().openDir(args[1], .{});
    const c: Bytes = try dir.readFileAlloc(a, "C.marshal", 1 << 24);
    const e: Bytes = try dir.readFileAlloc(a, "E.marshal", 1 << 24);
    const p: Bytes = try dir.readFileAlloc(a, "F.pyc", 1 << 24);
    const src: Bytes = try dir.readFileAlloc(a, "F.py", 1 << 24);
    const y: Bytes = try dir.readFileAlloc(a, "F.ymlc", 1 << 24);
    const out = std.io.getStdOut().writer();
    const f = pycF(p) catch return refuse();
    const n = @"@els"(c, f, e) catch return refuse();
    const yf = ymlcF(a, y) catch return refuse();
    var rc: u8 = 0;
    const rows = [_]struct { name: Bytes, got: usize, want: usize }{
        .{ .name = "@els: log(s)+#F gives e^s bit for bit", .got = n.back, .want = N },
        .{ .name = "e^s-log(s) gives #F bit for bit", .got = n.whole, .want = N },
        .{ .name = "bytes of #F in F.ymlc (base 85) as in F.pyc", .got = if (std.mem.eql(u8, yf, f)) f.len else 0, .want = f.len },
        .{ .name = "files that are valid utf-8 (C.marshal, F.pyc)", .got = @as(usize, @intFromBool(std.unicode.utf8ValidateSlice(c))) + @intFromBool(std.unicode.utf8ValidateSlice(p)), .want = 0 },
        .{ .name = "files that are valid utf-8 (F.py, F.ymlc)", .got = @as(usize, @intFromBool(std.unicode.utf8ValidateSlice(src))) + @intFromBool(std.unicode.utf8ValidateSlice(y)), .want = 2 },
    };
    for (rows) |r| {
        const ok = r.got == r.want;
        if (!ok) rc = 125;
        try out.print("CHNK|els|Zig|{s}|{d}{s}{d}|{s}\n", .{ r.name, r.got, if (ok) "==" else "!=", r.want, if (ok) "root=$elihu3tz|env=$els|ran=container" else "exit=125|ran=container" });
    }
    try out.print("CHNK|els|Zig|its own cos, sin beside the bytes|{d} of {d}|its own log|{d} of {d}|co-authored|ran=container\n", .{ n.own_exp, N, n.own_log, N });
    return rc;
}
fn refuse() !u8 {
    try std.io.getStdOut().writer().print("CHNK|els|Zig|read|the bytes are not the expected marshal|exit=125|ran=container\n", .{});
    return 125;
}
