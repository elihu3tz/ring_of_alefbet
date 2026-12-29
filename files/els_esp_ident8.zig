//! CHNK | @elihu3tz | .els | ESP | ident=8
//! Logical representation only. No GPIO, MOS/FET, network or execution binding.
//! u8[int8]=uint8 is represented by [8]u8 with a checked i8 index.
//! Slots 0..6 remain opaque; slot 7 is placement/control.
//! Owner-provided receipts are preserved verbatim. Actual blob reads returned
//! HTTP 404; no original bytes were available to validate their digests.
//! No Python or PYC content is loaded or executed.

const std = @import("std");

pub const namespace = "@elihu3tz";
pub const environment = ".els";
pub const ident: usize = 8;
pub const uint8 = u8;
pub const int8 = i8;
pub const EspTerminals = [ident]uint8;
pub const Payload = [ident - 1]uint8;
pub const placement_index = ident - 1;

pub fn frame(payload: Payload, placement: uint8) EspTerminals {
    var terminals: EspTerminals = undefined;
    @memcpy(terminals[0..placement_index], &payload);
    terminals[placement_index] = placement;
    return terminals;
}

pub fn terminal(terminals: EspTerminals, index: int8) ?uint8 {
    if (index < 0 or index >= @as(int8, @intCast(ident))) return null;
    return terminals[@as(usize, @intCast(index))];
}

pub fn payloadOf(terminals: EspTerminals) Payload {
    return terminals[0..placement_index].*;
}

pub fn placementOf(terminals: EspTerminals) uint8 {
    return terminals[placement_index];
}

comptime {
    if (@bitSizeOf(uint8) != ident or @sizeOf(EspTerminals) != ident)
        @compileError("ident=8 requires eight unsigned 8-bit slots");
}

pub const receipt =
    \\CHNK|owner|all|mount|MOS|source|els-status.pyamlc|bytes=334|sha256=25cfbfd9b4377ff47a5e8fbf22dfeba89e19f1048f89ac8db22651086ab861c8
    \\CHNK|owner|all|mount|MOS|els_status|bytes=137|sha256=3dbe64d9f7b017cc68aa4393cc3871dcecda8f2b27c10a0422742b24ee33efd6
    \\CHNK|mount.pyc|exit=0
    \\CHNK|mount|cmp els_status source|exit=0
    \\CHNK|py vs pyc|diff output|exit=0
    \\CHNK|md5|els_status|0f18a52840a3cfa120190fc91b72a364|0f18a52840a3cfa120190fc91b72a364
    \\CHNK|sha256|els_status|3dbe64d9f7b017cc68aa4393cc3871dcecda8f2b27c10a0422742b24ee33efd6|3dbe64d9f7b017cc68aa4393cc3871dcecda8f2b27c10a0422742b24ee33efd6
    \\CHNK|gitblob|els_status|f1b10f15707ed195f481d3b1f9fb1222dcdc4f0e
    \\CHNK|pyc|bytes=4660|magic=f30d0d0a|gitblob=45c2fae16c86ba528f3c046e6049a13888d41b35
    \\CHNK|pyc|md5|9096fcc0ef2a69d3a4ca6c603e4a28ba
    \\CHNK|pyc|sha256|e388daffdfa83960dd34525381d6a883b50b7b7ad57c71b471a67305a2ae01ee
;

pub const source = struct {
    pub const bytes: usize = 334;
    pub const sha256 = "25cfbfd9b4377ff47a5e8fbf22dfeba89e19f1048f89ac8db22651086ab861c8";
};

pub const status = struct {
    pub const bytes: usize = 137;
    pub const md5 = "0f18a52840a3cfa120190fc91b72a364";
    pub const source_md5 = "0f18a52840a3cfa120190fc91b72a364";
    pub const sha256 = "3dbe64d9f7b017cc68aa4393cc3871dcecda8f2b27c10a0422742b24ee33efd6";
    pub const source_sha256 = "3dbe64d9f7b017cc68aa4393cc3871dcecda8f2b27c10a0422742b24ee33efd6";
    pub const gitblob = "f1b10f15707ed195f481d3b1f9fb1222dcdc4f0e";
};

pub const pyc = struct {
    pub const bytes: usize = 4660;
    pub const magic = [4]uint8{ 0xf3, 0x0d, 0x0d, 0x0a };
    pub const md5 = "9096fcc0ef2a69d3a4ca6c603e4a28ba";
    pub const sha256 = "e388daffdfa83960dd34525381d6a883b50b7b7ad57c71b471a67305a2ae01ee";
    pub const gitblob = "45c2fae16c86ba528f3c046e6049a13888d41b35";
};

pub const reported_exit = struct {
    pub const mount_pyc: u8 = 0;
    pub const cmp: u8 = 0;
    pub const diff: u8 = 0;
};

pub const State = enum { T, F, U };
pub const observed = struct {
    pub const source_bytes: State = .U;
    pub const status_bytes: State = .U;
    pub const pyc_bytes: State = .U;
    pub const hardware_binding: State = .U;
    pub const runtime_connection: State = .U;
    pub const execution = "NOT_EXECUTED";
};

fn eq(a: []const u8, b: []const u8) bool {
    return std.mem.eql(u8, a, b);
}

/// Equality of owner-reported metadata only.
pub fn reportedConsistent() bool {
    return reported_exit.mount_pyc == 0 and reported_exit.cmp == 0 and
        reported_exit.diff == 0 and eq(status.md5, status.source_md5) and
        eq(status.sha256, status.source_sha256);
}

fn sha256Matches(bytes: []const uint8, expected: []const u8) bool {
    var digest: [32]u8 = undefined;
    std.crypto.hash.sha2.Sha256.hash(bytes, &digest, .{});
    const hex = std.fmt.bytesToHex(digest, .lower);
    return eq(&hex, expected);
}

fn md5Matches(bytes: []const uint8, expected: []const u8) bool {
    var digest: [16]u8 = undefined;
    std.crypto.hash.Md5.hash(bytes, &digest, .{});
    const hex = std.fmt.bytesToHex(digest, .lower);
    return eq(&hex, expected);
}

/// Git SHA-1 of "blob <decimal byte count>\x00" followed by the exact bytes.
fn gitBlobMatches(bytes: []const uint8, expected: []const u8) bool {
    var storage: [64]u8 = undefined;
    const header = std.fmt.bufPrint(&storage, "blob {d}\x00", .{bytes.len}) catch return false;
    var h = std.crypto.hash.Sha1.init(.{});
    h.update(header);
    h.update(bytes);
    var digest: [20]u8 = undefined;
    h.final(&digest);
    const hex = std.fmt.bytesToHex(digest, .lower);
    return eq(&hex, expected);
}

/// Optional byte verification. Never evaluates PYAMLC, Python or bytecode.
pub fn verifySource(bytes: []const uint8) bool {
    return bytes.len == source.bytes and sha256Matches(bytes, source.sha256);
}

pub fn verifyStatus(bytes: []const uint8) bool {
    return bytes.len == status.bytes and md5Matches(bytes, status.md5) and
        sha256Matches(bytes, status.sha256) and gitBlobMatches(bytes, status.gitblob);
}

/// Compare the two extracted status byte streams, not the 334-byte container.
pub fn verifyStatusPair(from_source: []const uint8, from_pyc: []const uint8) bool {
    return eq(from_source, from_pyc) and verifyStatus(from_source) and verifyStatus(from_pyc);
}

pub fn verifyPyc(bytes: []const uint8) bool {
    return bytes.len == pyc.bytes and eq(bytes[0..pyc.magic.len], &pyc.magic) and
        md5Matches(bytes, pyc.md5) and sha256Matches(bytes, pyc.sha256) and
        gitBlobMatches(bytes, pyc.gitblob);
}

test "eight unsigned ESP terminals, seven opaque bytes plus placement" {
    const input = Payload{ 0x00, 0xff, 0x01, 0x80, 0x7f, 0x55, 0xaa };
    const f = frame(input, 0x93);
    try std.testing.expectEqual(@as(usize, 8), @sizeOf(EspTerminals));
    try std.testing.expectEqualSlices(u8, &input, &payloadOf(f));
    try std.testing.expectEqual(@as(u8, 0x93), placementOf(f));
    for (0..ident) |n| {
        try std.testing.expectEqual(f[n], terminal(f, @intCast(n)).?);
    }
    try std.testing.expect(terminal(f, -1) == null);
    try std.testing.expect(terminal(f, 8) == null);
}

test "reported equality is not original-byte verification" {
    try std.testing.expect(reportedConsistent());
    try std.testing.expect(!verifySource(""));
    try std.testing.expect(!verifyStatus(""));
    try std.testing.expect(!verifyPyc(""));
    try std.testing.expect(!verifyStatusPair("", ""));
    try std.testing.expectEqual(State.U, observed.hardware_binding);
}

