{@body const H="9cd5aa42272a327183fe4eee255d5bdde8b34a7f97d4384dcc3e1292a9f039cc"}
{@body const [unit,setUnit]=DIL.useState("3")}
{@body const [base,setBase]=DIL.useState("85501088")}
{@body const [display,setDisplay]=DIL.useState("ratio")}
{@body const n=BigInt(base)}
{@body const fragments=H.match(new RegExp(`.{1,${Number(unit)*2}}`,"g"))||[]}
{@body const data=fragments.map((hex,i)=>{const v=BigInt("0x"+hex);return {i,hex,v,bytes:hex.length/2,q:n/v,r:n%v,ratio:Number(n)/Number(v)}})}
{@body const fmt=(v)=>v.toLocaleString("en-US",{maximumFractionDigits:8})}
{@body const ratioFmt=(v)=>v===0?"0":v<0.000001?v.toExponential(8):v<0.01?v.toFixed(10):v<1?v.toFixed(8):v.toLocaleString("en-US",{maximumFractionDigits:5})}
<box border radius="xl" padding={3} gap={3}>
  <text weight="medium">מספר הבייטים להשוואה</text>
  <radio-group direction="col" value={base} onChange={setBase}>
    <radio value="85501088">85,501,088</radio>
    <radio value="41981627">41,981,627 (הגודל המקורי)</radio>
  </radio-group>
  <divider color="subtle"/>
  <text weight="medium">גודל פרגמנט ב־SHA</text>
  <grid columns={4} gap={2}>
    {#each Array.from({length:8},(_,i)=>String(i+1)) as s}
      <grid-item key={s}>
        <button block color={unit===s?"primary":"secondary"} variant={unit===s?"solid":"outline"} onClick={()=>setUnit(s)}>{s}</button>
      </grid-item>
    {/each}
  </grid>
  <segmented-control block={false} size="md" value={display} onChange={setDisplay} options={[{label:"יחס מדויק בקירוב",value:"ratio"},{label:"מנה ושארית",value:"division"}]}/>
  <row justify="between" align="center">
    <box gap={1}>
      <title size="lg" tabularNums>{data.length} פרגמנטים</title>
      <caption>{unit} בייטים לכל פרגמנט מלא</caption>
    </box>
    <button size="sm" variant="outline" color="secondary" onClick={()=>GenUI.copy(data.map(x=>`${x.i+1}\t${x.hex}\t${x.v}\t${ratioFmt(x.ratio)}\t${x.q}\t${x.r}`).join("\n"))}><icon name="copy" size="xs"/> העתק</button>
  </row>
  <table>
    <table-row>
      <table-cell width="8%"><text color="secondary" size="xs">#</text></table-cell>
      <table-cell><text color="secondary" size="xs">HEX</text></table-cell>
      <table-cell align="end"><text color="secondary" size="xs">ערך עשרוני</text></table-cell>
      <table-cell align="end"><text color="secondary" size="xs">{display==="ratio"?"יחס Bytes/Fragment":"מנה / שארית"}</text></table-cell>
    </table-row>
    {#each data as d}
      <table-row>
        <table-cell><text size="xs" color="secondary">{d.i+1}</text></table-cell>
        <table-cell>
          <box gap="2px">
            <text size="xs" weight="medium">{d.hex}</text>
            {#if d.bytes<Number(unit)}
              <caption>שארית {d.bytes} בייטים</caption>
            {/if}
          </box>
        </table-cell>
        <table-cell align="end"><text size="xs" tabularNums>{d.v.toLocaleString("en-US")}</text></table-cell>
        <table-cell align="end">
          {#if display==="ratio"}
            <text size="xs" weight="medium" tabularNums>{ratioFmt(d.ratio)}</text>
          {:else}
            <box gap="2px" align="end">
              <text size="xs" tabularNums>Q = {d.q.toLocaleString("en-US")}</text>
              <text size="xs" color="secondary" tabularNums>R = {d.r.toLocaleString("en-US")}</text>
            </box>
          {/if}
        </table-cell>
      </table-row>
    {/each}
  </table>
</box>
