// method.jsonnet
local zero = std.length([]);
local unit = std.length([true]);
local bit  = std.length([false, true]);
local ident(n) = std.pow(bit, n);
local source = {
  owner: "elihu3tz",
  repository: "ring_of_alefbet",
  ref: "refs/heads/els/gpdot-r-hed",
  commit_sha: "463c00a3f8f1ed4fa96b3cf23f8677e2356f1a89",
  tree_sha: "4814ffe53087d858c3d23b1e5d1241d0654d25ca",
  core: {
    path: "ledger/ran/.gitignore",
    blob_sha: "9150a3180bfcd77d8e9e40d085de8f60a292d7c0",
  },
  remainder: {
    path: "ledger/ran/.githistory",
    blob_sha: "4bfeb54e89d5a43422638ad678a5529737dc1d7e",
  },
};
function(n=unit)
local i = ident(n);
{
  METHOD: {
    operands: ["A", "B"],
    distinct_repositories: "T",
    HADAMARD: "A ⊙ B",
    NAND: "J - (A ⊙ B)",
    XOR: "A + 2*(-(A ⊙ B)) + B",
    AND: "A ⊙ B",
    NOT: {
      GITIGNORE: "GITHISTORY",
      GITHISTORY: "GITIGNORE",
    },
    ident: i,
    eligibility: {
      NAND: "T",
      XOR: if i == bit then "T" else "F",
      AND: if i == bit then "T" else "F",
      NOT: "DISTINCT_REPOSITORIES(A,B)",
    },
    core: source.core,
    remainder: source.remainder,
    GITKEEP: {
      role: "STRUCTURE",
      preserve: "EMPTY",
      blob_sha: null,
    },
    GITBLOB: {
      role: "CONTENT",
      identity: "object_sha",
      core_sha: source.core.blob_sha,
      remainder_sha: source.remainder.blob_sha,
    },
    GITNOTE: {
      role: "METADATA",
      target: "object_sha",
      ref: "refs/notes/",
      target_sha: null,
      observed: {
        ref: "refs/notes/stdout",
        ref_sha: "814147a077814100b799df273cc12ff1f5aad31b",
      },
    },
    GITLINK: {
      role: "CONNECTION",
      mode: "160000",
      commit_sha: null,
    },
    HEAD: {
      role: "COORDINATION",
      preserve: "T",
      observed: {
        ref: source.ref,
        commit_sha: source.commit_sha,
        tree_sha: source.tree_sha,
      },
    },
  },
  source: source,
}
