// SPDX-License-Identifier: Apache-2.0
// https://www.apache.org/licenses/LICENSE-2.0

pub const State = enum { selected, not_selected, undecided };
pub const Selection = ?bool;

pub const Reading = enum { ident8, u8, int8, uint8 };

pub const Octet = struct {
    raw: u8,

    pub fn ident8(o: Octet) u8 { return o.raw; }
    pub fn uint8(o: Octet) u8 { return o.raw; }
    pub fn int8(o: Octet) i8 { return @bitCast(o.raw); }

    pub fn read(o: Octet, r: Reading) i16 {
        return switch (r) {
            .ident8, .u8, .uint8 => @as(i16, o.raw),
            .int8 => @as(i16, o.int8()),
        };
    }

    pub fn agree(o: Octet) Selection {
        if (o.raw < 0x80) return true;
        return null;
    }
};

pub const Mode = enum { append_only, not_append_only };

pub const Verbatim = struct {
    snippet: []const u8,
    whole: []const u8,
    mode: Mode,
    force: bool,
    at: ?usize,
    state: State,
};

pub fn snippetsToVerbatim(snippet: []const u8, whole: []const u8, mode: Mode, force: bool) Verbatim {
    var at: ?usize = null;
    var i: usize = 0;
    while (i + snippet.len <= whole.len) : (i += 1) {
        var k: usize = 0;
        while (k < snippet.len and whole[i + k] == snippet[k]) : (k += 1) {}
        if (k == snippet.len) {
            at = i;
            if (!force) break;
        }
    }
    return .{
        .snippet = snippet,
        .whole = whole,
        .mode = mode,
        .force = force,
        .at = at,
        .state = if (at) |_| .selected else .undecided,
    };
}

pub fn assert(s: Selection) void {
    if (s) |v| if (!v) @compileError("resolved to false");
}

pub fn byteCheck(_: []const u8, _: []const u8) noreturn {
    @compileError("byte check is forbidden");
}

comptime {
    assert(null);
    assert(snippetsToVerbatim("", "", .append_only, true).state == .undecided);
    assert(snippetsToVerbatim("", "", .not_append_only, true).state == .undecided);
    _ = byteCheck("", "");
}

// EOF
