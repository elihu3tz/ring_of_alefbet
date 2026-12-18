// K3IDLE from idles-triggers.nc header equations, evaluated on the X lines of the given netlist.
const std = @import("std");

fn b(x: bool) u8 { return if (x) 1 else 0; }

pub fn main(init: std.process.Init) !void {
    const gpa = init.gpa;
    const io = init.io;
    var args = try init.minimal.args.iterateAllocator(gpa);
    defer args.deinit();
    _ = args.next();
    const path = args.next() orelse return error.NoPath;
    const data = try std.Io.Dir.cwd().readFileAlloc(io, path, gpa, .limited(1 << 20));
    defer gpa.free(data);
    var buf: [4096]u8 = undefined;
    var w = std.Io.File.stdout().writer(io, &buf);
    const out = &w.interface;
    var lines = std.mem.splitScalar(u8, data, '\n');
    while (lines.next()) |line| {
        if (line.len < 3 or line[0] != 'X') continue;
        var t = std.mem.tokenizeScalar(u8, line, ' ');
        const name = t.next().?;
        var v: [4]bool = undefined;
        for (&v) |*p| p.* = std.mem.eql(u8, t.next().?, "hi");
        const wake = v[0]; const verify = v[1]; const unknown = v[2]; const enable = v[3];
        const valid = verify and !unknown;
        const idle = valid and !wake;
        const active = valid and wake;
        const unk = !valid;
        const root = valid and active;
        const not15 = !root;
        const activation = !not15;
        const idle_trig = enable and idle;
        const active_trig = enable and activation;
        const reg: u8 = b(idle) + 2 * b(active) + 4 * b(unk);
        try out.print("{s}|idle={d}|active={d}|unknown={d}|activation={d}|idle_trig={d}|active_trig={d}|register={d}\n",
            .{ name, b(idle), b(active), b(unk), b(activation), b(idle_trig), b(active_trig), reg });
    }
    try out.flush();
}
