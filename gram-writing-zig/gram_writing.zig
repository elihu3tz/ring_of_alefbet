//! gram.writing/v1 in Zig 0.17. Single file, std only.
//!   zig run gram_writing.zig -- check
//!   zig run gram_writing.zig -- template
//!   zig run gram_writing.zig -- remember <date> <user_quote> [agent_note]
//!   zig run gram_writing.zig -- tri <U|B|F|T|name>
const std = @import("std");

pub const template = @embedFile("gram-writing.toml");

pub const Tri = enum(u2) {
    U = 0b00,
    B = 0b01,
    F = 0b10,
    T = 0b11,

    pub fn parse(s: []const u8) ?Tri {
        if (s.len != 1) return null;
        return switch (s[0]) {
            'U' => .U,
            'B' => .B,
            'F' => .F,
            'T' => .T,
            else => null,
        };
    }
};

pub const Field = struct { name: []const u8, value: Tri };

/// [observation] and [memory.provenance], as written in the template.
pub const observation = [_]Field{
    .{ .name = "writing_template", .value = .T },
    .{ .name = "memory_reported", .value = .T },
    .{ .name = "memory_verified", .value = .U },
    .{ .name = "global_persistence", .value = .U },
    .{ .name = "provenance.sha", .value = .U },
    .{ .name = "provenance.ref", .value = .U },
    .{ .name = "provenance.trace", .value = .U },
};

pub const memory_path = "MEMORY.md";
pub const auto_activate = false;

/// Anything not defined here is F.
pub fn lookup(name: []const u8) Tri {
    if (Tri.parse(name)) |t| return t;
    for (observation) |f| if (std.mem.eql(u8, f.name, name)) return f.value;
    return .F;
}

/// One Markdown line: - <date>: "<user_quote>" (<agent_note>)
pub fn formatLine(buf: []u8, date: []const u8, quote: []const u8, note: ?[]const u8) ![]u8 {
    if (note) |n| return std.fmt.bufPrint(buf, "- {s}: \"{s}\" ({s})\n", .{ date, quote, n });
    return std.fmt.bufPrint(buf, "- {s}: \"{s}\"\n", .{ date, quote });
}

/// Append only: creates if absent, never truncates, writes at the current end.
fn append(io: std.Io, line: []const u8) !void {
    const file = try std.Io.Dir.cwd().createFile(io, memory_path, .{ .truncate = false });
    defer file.close(io);
    const end = try file.length(io);
    try file.writePositionalAll(io, line, end);
}

fn out(io: std.Io, bytes: []const u8) !void {
    try std.Io.File.stdout().writeStreamingAll(io, bytes);
}

/// Zig 0.17: main receives std.process.Init (allocator, io, args).
pub fn main(init: std.process.Init) !u8 {
    const io = init.io;
    const args = try init.minimal.args.toSlice(init.arena.allocator());

    if (args.len < 2) {
        std.debug.print("usage: check | template | remember <date> <quote> [note] | tri <name>\n", .{});
        return 2;
    }
    const cmd = args[1];

    if (std.mem.eql(u8, cmd, "template")) {
        try out(io, template);
        return 0;
    }
    if (std.mem.eql(u8, cmd, "check")) {
        std.debug.print("schema gram.writing/v1 ident=2 auto_activate={}\n", .{auto_activate});
        for (observation) |f|
            std.debug.print("{s} = {s} (0b{b:0>2})\n", .{ f.name, @tagName(f.value), @intFromEnum(f.value) });
        return 0;
    }
    if (std.mem.eql(u8, cmd, "tri") and args.len == 3) {
        const t = lookup(args[2]);
        std.debug.print("{s} = {s} (0b{b:0>2})\n", .{ args[2], @tagName(t), @intFromEnum(t) });
        return 0;
    }
    if (std.mem.eql(u8, cmd, "remember") and (args.len == 4 or args.len == 5)) {
        var buf: [4096]u8 = undefined;
        const line = try formatLine(&buf, args[2], args[3], if (args.len == 5) args[4] else null);
        try append(io, line);
        try out(io, line);
        return 0;
    }
    std.debug.print("unknown command: F\n", .{});
    return 125;
}

test "logic codes" {
    try std.testing.expectEqual(@as(u2, 0b00), @intFromEnum(Tri.U));
    try std.testing.expectEqual(@as(u2, 0b01), @intFromEnum(Tri.B));
    try std.testing.expectEqual(@as(u2, 0b10), @intFromEnum(Tri.F));
    try std.testing.expectEqual(@as(u2, 0b11), @intFromEnum(Tri.T));
}

test "undefined is F" {
    try std.testing.expectEqual(Tri.F, lookup("not_defined"));
    try std.testing.expectEqual(Tri.U, lookup("memory_verified"));
}

test "memory line" {
    var buf: [256]u8 = undefined;
    try std.testing.expectEqualStrings("- 2026-12-17: \"q\" (n)\n", try formatLine(&buf, "2026-12-17", "q", "n"));
    try std.testing.expectEqualStrings("- 2026-12-17: \"q\"\n", try formatLine(&buf, "2026-12-17", "q", null));
}
