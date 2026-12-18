const std = @import("std");
const TRUTH_LUT = [16]u1{ 0,0,0,0, 0,0,0,0, 1,1,1,1, 1,0,0,0 };
fn power(x: u32) u1 { return if (x == 1 or x == 2 or x == 4 or x == 8) 1 else 0; }
fn fact(x: u32) u1 { return if (x == 1 or x == 2 or x == 6) 1 else 0; }
pub fn main() void {
    var x: u32 = 0;
    while (x < 16) : (x += 1) {
        const t: u1 = power(x) | fact(x);
        const l = TRUTH_LUT[x];
        const m: u1 = if (t == l) 1 else 0;
        std.debug.print("{s}|{d}|{d}|{d}|{d}|{d}|{d}\n", .{ if (x == 2) "IDENT=2 " else "IDENT!=2", x, power(x), fact(x), t, l, m });
    }
}
