// Val Town interval val (every 5 minutes; interval chosen by the agent = F).
// Fires workflow_dispatch for bus-wake.yml on elihu3tz/ring_of_alefbet.
// Token is read only from the Val Town env secret GH_BUS_DISPATCH
// (fine-grained token, ring_of_alefbet only, Actions: write). No token in code.
export default async function (interval: Interval) {
  const token = Deno.env.get("GH_BUS_DISPATCH");
  if (!token) {
    console.log("CHNK|valtown|bus-wake|dispatch|GH_BUS_DISPATCH=U");
    return;
  }
  const r = await fetch(
    "https://api.github.com/repos/elihu3tz/ring_of_alefbet/actions/workflows/bus-wake.yml/dispatches",
    {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
        Accept: "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "bus-wake-dispatch",
      },
      body: JSON.stringify({ ref: "@elihu3tz", inputs: { mode: "file" } }),
    },
  );
  console.log(`CHNK|valtown|bus-wake|dispatch|${r.status === 204 ? "T" : "F"}|status=${r.status}|last=${interval.lastRunAt ?? "-"}`);
}
