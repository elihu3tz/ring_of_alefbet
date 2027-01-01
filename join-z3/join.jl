# join.jl: join.js in Julia. Same input files, same bytes on stdout; a missing file or a wrong count ends with exit 1, as in node.
const root = raw"$elihu3tz"
const env = raw"$els"

const A = [
    149,142,59,25,179,189,117,243,
    12,221,202,244,94,100,174,69,
    247,76,119,231,32,252,207,133,
    59,242,37,52,33,189,233,78
]

const B = [
    127,208,30,235,70,125,61,98,
    153,93,228,180,209,254,237,52,
    188,47,10,156,159,159,215,94,
    107,110,46,108,219,126,100,59
]

const C = [
    234,127,229,246,253,194,202,157,
    247,162,63,75,175,155,83,251,
    75,243,253,123,255,99,56,251,
    212,157,219,219,254,195,159,245
]

function parse_cnf(source)
    comments = String[]
    clauses = Vector{Int}[]
    variables = 0
    declared = -1
    clause = Int[]

    for line in split(source, r"\r?\n")
        s = strip(line)

        isempty(s) && continue

        if startswith(s, "c ")
            push!(comments, s)
        elseif startswith(s, "p cnf ")
            words = split(s)
            variables = parse(Int, words[3])
            declared = parse(Int, words[4])
        else
            for token in split(s)
                literal = parse(Int, token)

                if literal == 0
                    push!(clauses, clause)
                    clause = Int[]
                else
                    push!(clause, literal)
                end
            end
        end
    end

    if !isempty(clause) || length(clauses) != declared
        error("Invalid DIMACS CNF")
    end

    return (; variables, clauses, comments)
end

branch = parse_cnf(read("chnk_branch.cnf", String))

base85 = parse_cnf(read("els_elihu3tz_base85.cnf", String))

clauses = copy(branch.clauses)

for clause in base85.clauses
    push!(clauses, [sign(literal) * (abs(literal) + branch.variables) for literal in clause])
end

offset = branch.variables + base85.variables

for i in 0:255
    a = offset + i + 1
    b = offset + 256 + i + 1
    c = offset + 512 + i + 1

    byte = div(i, 8) + 1
    bit = i % 8

    push!(clauses, [a, c])
    push!(clauses, [b, c])
    push!(clauses, [-a, -b, -c])

    push!(clauses, [(A[byte] >> bit) & 1 == 1 ? a : -a])
    push!(clauses, [(B[byte] >> bit) & 1 == 1 ? b : -b])
    push!(clauses, [(C[byte] >> bit) & 1 == 1 ? c : -c])
end

cnf = """
c root=$(root)
c env=$(env)
c FRAME=CHNK
c ENCODING=BASE85
c RELATION=NAND
c SOURCE=chnk_branch.cnf offset=0
$(join(branch.comments, "\n"))
c SOURCE=els_elihu3tz_base85.cnf offset=$(branch.variables)
$(join(base85.comments, "\n"))
c NAND_A=$(offset + 1)..$(offset + 256)
c NAND_B=$(offset + 257)..$(offset + 512)
c NAND_C=$(offset + 513)..$(offset + 768)
p cnf $(offset + 768) $(length(clauses))
$(join((join(c, " ") * " 0" for c in clauses), "\n"))
"""

write(stdout, cnf)
