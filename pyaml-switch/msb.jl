# msb.jl <frame>: Node.jl side, ident=8, $els $elihu3tz. Reads by the MSB only and hands the base 85 text on. exit 125 = the overlap breaks.
f = read(ARGS[1]); n = length(f)
c = f .>> 1
bad = count(i -> (f[i] & 0x01) != (c[mod1(i + 1, n)] >> 6), 1:n)
bad == 0 || (println(stderr, "overlap broken $bad/$n"); exit(125))
write(stdout, c)
