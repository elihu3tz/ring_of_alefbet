// els/elihu3tz/source.jsonnet
function(source, observed)
local zero = std.length([]);
local unit = std.length([true]);
local bit  = std.length([false, true]);
local ident(n) =
  std.pow(bit, n);
local log2n(i) =
  if std.type(i) != "number" then null
  else if i < unit then null
  else if i == unit then zero
  else if i % bit != zero then null
  else
    local n = log2n(i / bit);
    if n == null then null else n + unit;
local reverse(output, reference) = {
  observed: output,
  inferred: log2n(output),
  verified:
    self.inferred != null &&
    self.inferred == reference,
};
{
  source: source,
  metadata: {
    direction: "output-to-input",
    relation: {
      ident(n):: ident(n),
      log2n(i):: log2n(i),
    },
    anchors: {
      [key]: {
        ref: source.anchors[key].ref,
        x: reverse(
          observed.anchors[key].x,
          source.anchors[key].x
        ),
        y: reverse(
          observed.anchors[key].y,
          source.anchors[key].y
        ),
      }
      for key in std.objectFields(source.anchors)
    },
  },
}
