// els/activation.jsonnet
function(source, observed, root_anchor, gate)
local els = {
  runtime: {
    engine: import "elihu3tz/source.jsonnet",
  },
  namespace: {
    elihu3tz: {
      source: source,
      ".x": observed,
      mos: {
        "root_anchor.mos": {
          sec_protocol: root_anchor.sec_protocol,
          author: root_anchor.author,
          author_reset_rule: root_anchor.author_reset_rule,
          root_hmac_sha256: root_anchor.root_hmac_sha256,
          source_blob_sha: root_anchor.source_blob_sha,
          final_blob_sha: root_anchor.final_blob_sha,
          verified_lines: root_anchor.verified_lines,
          sinusoidal_depth: root_anchor.sinusoidal_depth,
        },
        "gate.mos": {
          sec: gate.sec,
          author: gate.author,
          reset_policy: gate.reset_policy,
          challenge_token: gate.challenge_token,
          data_blob_sha: gate.data_blob_sha,
          hmac_seal: gate.hmac_seal,
        },
      },
    },
  },
};
local ns = els.namespace.elihu3tz;
local result = els.runtime.engine(
  ns.source,
  ns[".x"]
);
result + {
  environment: "els",
  namespace: "elihu3tz",
  metadata+: {
    mos: ns.mos,
  },
}
