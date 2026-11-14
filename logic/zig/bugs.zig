// bugs.zig -- the bug layer.
// Every bug is raw bytes (u8[]): no encoding is imposed on it.
// The arena is the bugs' virtual memory; a bug's address is its offset in it.
//
// Build:  zig build-lib -dynamic -O ReleaseSafe bugs.zig      -> bugs.dll

const CAPACITY: usize = 1 << 20; // 1 MiB

var arena: [CAPACITY]u8 = undefined;
var used: usize = 0;
var count: usize = 0;

/// Place a bug: copy its bytes into the arena.
/// Returns its address, or -1 if it does not fit.
export fn bug_place(bytes: [*]const u8, len: usize) i64 {
    if (len > CAPACITY - used) return -1;
    const addr = used;
    var i: usize = 0;
    while (i < len) : (i += 1) arena[addr + i] = bytes[i];
    used += len;
    count += 1;
    return @intCast(addr);
}

export fn bug_count() usize {
    return count;
}

export fn bug_used() usize {
    return used;
}

/// Copy up to `len` bytes from `addr` into `out`. Returns how many were copied.
export fn bug_read(addr: usize, out: [*]u8, len: usize) usize {
    if (addr >= used) return 0;
    const n = @min(len, used - addr);
    var i: usize = 0;
    while (i < n) : (i += 1) out[i] = arena[addr + i];
    return n;
}

export fn bug_reset() void {
    used = 0;
    count = 0;
}
