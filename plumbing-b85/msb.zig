//! msb.zig: the plumbing chain in base 85 as a cyclic frame of u8, ident=8, read by the MSB only. No std: its LLVM IR is the artifact.
//! Owner, 2026-12-23: "אבל אני רוצה את הכפילות. זה מה שמחזיק את הביט ה8 החופף עם הראשון של הבא אז בנה עם רגיסטר / עשה MSB ONLY"
//! Owner's FRAME.ts of the same day: ((payload(i) << 1) | (payload(i + 1) >>> 6)) & 0xff, payload = & 0x7f. Reg is the register made for it (frame7.zig).
//! Our reading: here a step is one base 85 character. It is under 0x80, so & 0x7f takes nothing from it, and the free bit holds the overlap.
const chain = @embedFile("chain.b85");

pub const Reg = extern struct {
    bits: u8 = 0,
    /// First load: 7 bits into bits[7..1]; bit[0] waits for the next step.
    pub fn load(self: *Reg, step: u8) void {
        self.bits = step << 1;
    }
    /// One step: closes the pending byte with the MSB of the new step, then keeps the new step (MSB included) in the register.
    pub fn push(self: *Reg, step: u8) u8 {
        const p: u7 = @truncate(step);
        const out = self.bits | @as(u8, p >> 6);
        self.bits = @as(u8, p) << 1;
        return out;
    }
};

export fn chain_len() usize {
    return chain.len;
}

/// src[0..n] -> the cyclic frame, through the register.
export fn frame(src: [*]const u8, n: usize, out: [*]u8) void {
    if (n == 0) return;
    var reg = Reg{};
    reg.load(src[0]);
    for (0..n) |i| out[i] = reg.push(src[(i + 1) % n]);
}

/// The frame of the chain that is held in this module.
export fn chain_frame(out: [*]u8) void {
    frame(chain, chain.len, out);
}

/// Reads a frame alone, without its source: out[i] = the 7 bits of step i. Answers how many overlaps differ: bit[0] of a byte against bit[7], the MSB, of the next.
export fn read_msb(in: [*]const u8, n: usize, out: [*]u8) usize {
    var bad: usize = 0;
    for (0..n) |i| {
        out[i] = in[i] >> 1;
        if (in[i] & 1 != in[(i + 1) % n] >> 7) bad += 1;
    }
    return bad;
}
