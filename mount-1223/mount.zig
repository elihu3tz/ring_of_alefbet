const Bytes = []const u8;

const Repo = struct {
    namespace: Bytes,
    name: Bytes,

    pub fn mount(self: Repo) MountPoint {
        return .{
            .repo = self,
            .target = ".els",
            .status = "NOT(executed)",
        };
    }
};

const MountPoint = struct {
    repo: Repo,
    target: Bytes,
    status: Bytes,
};

const ns: Bytes = "elihu3tz";

pub const stations = [_]Repo{
    .{ .namespace = ns, .name = "foldo1" },
    .{ .namespace = ns, .name = "ring-of-ma" },
    .{ .namespace = ns, .name = "ring_of_alefbet" },
};

pub const mounting_points = [_]MountPoint{
    stations[0].mount(),
    stations[1].mount(),
    stations[2].mount(),
};

pub const entry = .{
    .missing = [_]Bytes{ "hush-lib", "huch-core" },
    .regex = "^h(a|u)(s|b|c)h?[-.](git)?(lib|core)$",
    .matched = [_]Bytes{ "hash-core", "hub.gitlib" },
};

pub const execution = .{
    .namespace = ns,
    .repo = "chunkic",
    .runner_label = "els",
    .push = false,
    .status = "NOT(executed)",
};
