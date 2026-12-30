# Base.jl <base 64> <out>: Node.jl, the $els side: out of base 64 and into base 85, 4 bytes in 5 digits, the alphabet of els-model/els.zig.
using Base64
const A = collect(UInt8, "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#\$%&()*+-;<=>?@^_`{|}~")
b = base64decode(read(ARGS[1], String)); n = length(b); p = mod(-n, 4); append!(b, zeros(UInt8, p)); o = UInt8[]
for i in 1:4:length(b)
    v = foldl((s, x) -> s << 8 | UInt32(x), b[i:i+3]; init = UInt32(0))
    append!(o, [A[Int(v ÷ UInt32(85)^k % 85) + 1] for k in 4:-1:0])
end
write(ARGS[2], o[1:end-p])
