// els/activation.jsonnet

function(source, observed)

local els = {

  runtime: {
    engine: import "elihu3tz/source.jsonnet",
  },

  namespace: {
    elihu3tz: {
      source: source,
      ".x": observed,
    },
  },
};

local ns = els.namespace.elihu3tz;

els.runtime.engine(
  ns.source,
  ns[".x"]
)
