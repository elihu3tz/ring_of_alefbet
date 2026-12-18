// Zig port of the posted node.jl logic (classify + trigger), std only.
const std = @import("std");
pub const N: u6 = 1;
pub const IDENT: u32 = @as(u32, 1) << N; // 2^N
pub const TRIGGER = "Shell cwd was reset to ";
pub const IGNORE_PATH = "/.sch-state/cwd-reset.log";

// ^Shell cwd was reset to [^\r\n]+$
pub fn classify(line: []const u8) ?u32 {
    if (!std.mem.startsWith(u8, line, TRIGGER)) return null;
    const rest = line[TRIGGER.len..];
    if (rest.len == 0) return null;
    for (rest) |c| if (c == '\r' or c == '\n') return null;
    return IDENT;
}

const lines = [_][]const u8{
    "stack.bundle: roots { 0407364 09ca6a3 }",
    "main.bundle: roots { 90a9bc2 }",
    "main-node.bundle: roots { 90a9bc2 }",
    "run-node-logs.bundle: roots { 90a9bc2 }",
    "els-r-plumbing.bundle: roots { 231b3f0 }",
    "Shell cwd was reset to /home/user",
};

test "matrix: only the last line is IDENT=2" {
    for (lines[0 .. lines.len - 1]) |l| try std.testing.expect(classify(l) == null);
    try std.testing.expectEqual(@as(?u32, 2), classify(lines[lines.len - 1]));
}
test "edge cases" {
    try std.testing.expect(classify("Shell cwd was reset to ") == null);
    try std.testing.expect(classify("Shell cwd was reset to /a\nb") == null);
    try std.testing.expect(classify(" Shell cwd was reset to /a") == null);
}
