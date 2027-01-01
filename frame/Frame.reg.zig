// Frame.reg.zig: Frame.reg in Zig. The frame's structure is kept as given:
//   boundary = { ".dot" = 4, ".idot" = { horizontal = 2, vertical = 2 } }, format = ".tsx"
// Added: the connectivity between the nodes, derived from .dot and .idot.
// env = .els | root = @elihu3tz | namespace = .ymlc (github.com/elihu3tz)
const std = @import("std");

pub const Axis = enum { horizontal, vertical, diagonal };
pub const Format = enum { ts, tsx };

pub const Idot = struct { horizontal: u8, vertical: u8 };
pub const Boundary = struct { dot: u8, idot: Idot };
pub const Frame = struct { boundary: Boundary, format: Format };

// Frame.ctx: the frame, as const (satisfies SingleFrame: format = .tsx).
pub const frame: Frame = .{
    .boundary = .{ .dot = 4, .idot = .{ .horizontal = 2, .vertical = 2 } },
    .format = .tsx,
};

pub const Edge = struct { a: u8, b: u8, axis: Axis };

// The .dot nodes sit on a grid of side n (n*n = .dot). Two nodes are linked
// when they are neighbours in one row (horizontal) or one column (vertical).
fn side(comptime dots: u8) u8 {
    var n: u8 = 1;
    while (n * n < dots) n += 1;
    if (n * n != dots) @compileError(".dot must be a square number for a grid");
    return n;
}

pub fn edges(comptime f: Frame) [f.boundary.idot.horizontal + f.boundary.idot.vertical]Edge {
    const n = side(f.boundary.dot);
    const H = f.boundary.idot.horizontal;
    const V = f.boundary.idot.vertical;
    var out: [H + V]Edge = undefined;
    var h: usize = 0;
    var v: usize = 0;
    var i: u8 = 0;
    while (i < f.boundary.dot) : (i += 1) {
        const r = i / n;
        const c = i % n;
        if (c + 1 < n) {
            if (h >= H) @compileError(".idot.horizontal is smaller than the grid's horizontal links");
            out[h] = .{ .a = i, .b = i + 1, .axis = .horizontal };
            h += 1;
        }
        if (r + 1 < n) {
            if (v >= V) @compileError(".idot.vertical is smaller than the grid's vertical links");
            out[H + v] = .{ .a = i, .b = i + n, .axis = .vertical };
            v += 1;
        }
    }
    if (h != H or v != V) @compileError(".idot does not match the grid of .dot");
    return out;
}

// Frame.reg: the frame plus its links, fixed at compile time.
pub const reg = struct {
    pub const f = frame;
    pub const links = edges(frame);
};

// ---- idles -> dots ---------------------------------------------------------
// Each idle is connected to exactly one dot. The 22 letters run along the line
// א (north) .. ת (south) and are cut into .dot = 4 consecutive segments. The
// segments go round the ring n0 -> n1 -> n3 -> n2, so two idles that are
// neighbours on the line sit on the same dot or on two linked dots.
// A final letter sits on the dot of its letter; main sits on the dot of ל (source).
pub const Idle = struct { name: []const u8, inode: u8, of: ?[]const u8 = null };

pub const line = [_]Idle{
    .{ .name = "א", .inode = 0xE0 }, .{ .name = "ב", .inode = 0xE1 }, .{ .name = "ג", .inode = 0xE2 },
    .{ .name = "ד", .inode = 0xE3 }, .{ .name = "ה", .inode = 0xE4 }, .{ .name = "ו", .inode = 0xE5 },
    .{ .name = "ז", .inode = 0xE6 }, .{ .name = "ח", .inode = 0xE7 }, .{ .name = "ט", .inode = 0xE8 },
    .{ .name = "י", .inode = 0xE9 }, .{ .name = "כ", .inode = 0xEB }, .{ .name = "ל", .inode = 0xEC },
    .{ .name = "מ", .inode = 0xEE }, .{ .name = "נ", .inode = 0xF0 }, .{ .name = "ס", .inode = 0xF1 },
    .{ .name = "ע", .inode = 0xF2 }, .{ .name = "פ", .inode = 0xF4 }, .{ .name = "צ", .inode = 0xF6 },
    .{ .name = "ק", .inode = 0xF7 }, .{ .name = "ר", .inode = 0xF8 }, .{ .name = "ש", .inode = 0xF9 },
    .{ .name = "ת", .inode = 0xFA },
};
pub const finals = [_]Idle{
    .{ .name = "ך", .inode = 0xEA, .of = "כ" }, .{ .name = "ם", .inode = 0xED, .of = "מ" },
    .{ .name = "ן", .inode = 0xEF, .of = "נ" }, .{ .name = "ף", .inode = 0xF3, .of = "פ" },
    .{ .name = "ץ", .inode = 0xF5, .of = "צ" },
};
pub const main_idle = Idle{ .name = "main", .inode = 0x00, .of = "ל" };

pub const Bind = struct { idle: []const u8, inode: u8, dot: u8 };

fn ring(comptime f: Frame) [f.boundary.dot]u8 {
    // walk the grid's border: row 0 left->right, then the last column down,
    // the last row right->left, the first column up (n0 n1 n3 n2 for 2x2).
    const n = side(f.boundary.dot);
    var out: [f.boundary.dot]u8 = undefined;
    var k: usize = 0;
    var c: u8 = 0;
    while (c < n) : (c += 1) { out[k] = c; k += 1; }
    var r: u8 = 1;
    while (r < n) : (r += 1) { out[k] = r * n + (n - 1); k += 1; }
    if (n > 1) {
        var cc: i16 = n - 2;
        while (cc >= 0) : (cc -= 1) { out[k] = (n - 1) * n + @as(u8, @intCast(cc)); k += 1; }
        var rr: i16 = n - 2;
        while (rr >= 1) : (rr -= 1) { out[k] = @as(u8, @intCast(rr)) * n; k += 1; }
    }
    if (k != f.boundary.dot) @compileError("the ring needs every dot on the border");
    return out;
}

fn dotOfLine(comptime f: Frame, i: usize) u8 {
    const seg = (i * f.boundary.dot) / line.len;
    return ring(f)[seg];
}

fn indexOf(name: []const u8) usize {
    for (line, 0..) |l, i| if (std.mem.eql(u8, l.name, name)) return i;
    unreachable;
}

pub fn binds(comptime f: Frame) [line.len + finals.len + 1]Bind {
    var out: [line.len + finals.len + 1]Bind = undefined;
    for (line, 0..) |l, i| out[i] = .{ .idle = l.name, .inode = l.inode, .dot = dotOfLine(f, i) };
    for (finals, 0..) |l, j| out[line.len + j] = .{ .idle = l.name, .inode = l.inode, .dot = dotOfLine(f, indexOf(l.of.?)) };
    out[line.len + finals.len] = .{ .idle = main_idle.name, .inode = main_idle.inode, .dot = dotOfLine(f, indexOf(main_idle.of.?)) };
    return out;
}

pub const idles = binds(frame);

fn linked(a: u8, b: u8) bool {
    if (a == b) return true;
    for (reg.links) |e| if ((e.a == a and e.b == b) or (e.a == b and e.b == a)) return true;
    return false;
}

pub fn main() !void {
    const out = std.io.getStdOut().writer();
    try out.print("CHNK|Frame.reg|all|frame|T|dot={d}|idot.h={d}|idot.v={d}|format=.{s}|env=.els|root=@elihu3tz|ns=.ymlc\n", .{
        reg.f.boundary.dot, reg.f.boundary.idot.horizontal, reg.f.boundary.idot.vertical, @tagName(reg.f.format),
    });
    for (reg.links) |e| try out.print("CHNK|Frame.reg|all|link|T|n{d}--n{d}|axis={s}\n", .{ e.a, e.b, @tagName(e.axis) });
    for (idles) |b| try out.print("CHNK|Frame.reg|{s}|dot|T|idle={s}|inode={X:0>2}|dot=n{d}\n", .{ b.idle, b.idle, b.inode, b.dot });
}

test "every idle sits on one dot, every dot is used, line neighbours stay linked" {
    var used = [_]bool{false} ** frame.boundary.dot;
    for (idles) |b| {
        try std.testing.expect(b.dot < frame.boundary.dot);
        used[b.dot] = true;
    }
    for (used) |u| try std.testing.expect(u);
    var i: usize = 1;
    while (i < line.len) : (i += 1) try std.testing.expect(linked(idles[i - 1].dot, idles[i].dot));
    try std.testing.expectEqual(@as(usize, 28), idles.len);
}

test "frame keeps its structure and links match .idot" {
    try std.testing.expectEqual(@as(u8, 4), reg.f.boundary.dot);
    try std.testing.expectEqual(Format.tsx, reg.f.format);
    try std.testing.expectEqual(@as(usize, 4), reg.links.len);
    var h: u8 = 0;
    var v: u8 = 0;
    for (reg.links) |e| switch (e.axis) {
        .horizontal => h += 1,
        .vertical => v += 1,
        .diagonal => unreachable,
    };
    try std.testing.expectEqual(reg.f.boundary.idot.horizontal, h);
    try std.testing.expectEqual(reg.f.boundary.idot.vertical, v);
}
