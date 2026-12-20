// elihu3tz/source.jsonnet: the engine els/activation.jsonnet imports.
// Returns one DCF record (key: value lines) that base R reads with read.dcf(),
// so the R runtime needs no extra package. Observed values map to K3:
// true/"T" -> T, false/"F" -> F, anything else (null, missing) -> U.
function(source, x)
  local k3(v) =
    if v == true || v == "T" then "T"
    else if v == false || v == "F" then "F"
    else "U";
  local obs = if std.isObject(x) then x else { value: x };
  std.join("\n", [
    "Engine: R",
    "Source: " + source,
  ] + [
    "X-" + k + ": " + k3(obs[k])
    for k in std.objectFields(obs)
  ]) + "\n"
