# chnk-handshake check, in Elixir: wire on stdin, the same ACK/NAK line and exit as the bash checker.
# The law stays the owner's chnk_accum.sh (CHNK_LAW, default ./chnk_accum.sh).
min = 300
kand = fn
  a, b when a == "F" or b == "F" -> "F"
  "T", "T" -> "T"
  _, _ -> "U"
end
knot = fn
  "T" -> "F"
  "F" -> "T"
  _ -> "U"
end
kxor = fn
  a, b when a == "U" or b == "U" -> "U"
  a, b when a != b -> "T"
  _, _ -> "F"
end
nak = fn said, got -> IO.puts("NAK chnk/1 #{said} #{got}"); System.halt(3) end
all = case IO.binread(:stdio, :eof) do
  d when is_binary(d) -> d
  _ -> ""
end
with [head, body] <- String.split(all, "\n", parts: 2),
     ["HELLO", "chnk/1", said | _] <- String.split(head, " ", trim: true) do
  got = byte_size(body)
  if said != Integer.to_string(got), do: nak.(said, got)
  law = System.get_env("CHNK_LAW", "./chnk_accum.sh")
  tmp = Path.join(System.tmp_dir!(), "chnk-#{System.unique_integer([:positive])}")
  File.write!(tmp, body)
  {lawout, st} = System.cmd("sh", ["-c", "sh \"$1\" < \"$2\"", "sh", law, tmp])
  File.rm(tmp)
  recs = case Regex.scan(~r/^LAW [A-Z]* records=([0-9]*)$/m, lawout) do
    [] -> "-"
    l -> l |> List.last() |> List.last()
  end
  k = case st do
    0 -> "T"
    125 -> "F"
    _ -> "U"
  end
  sp = if got >= min, do: "T", else: "F"
  nand = knot.(kand.(k, sp))
  IO.puts("ACK chnk/1 #{got} #{recs} #{st} #{k} #{sp} #{nand} #{knot.(nand)} #{knot.(kxor.(k, sp))}")
  System.halt(st)
else
  _ -> nak.("-", "-")
end
