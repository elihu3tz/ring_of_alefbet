const fs = require("node:fs");

const root = String.raw`$elihu3tz`;
const env = String.raw`$els`;

const A = [
    149,142,59,25,179,189,117,243,
    12,221,202,244,94,100,174,69,
    247,76,119,231,32,252,207,133,
    59,242,37,52,33,189,233,78
];

const B = [
    127,208,30,235,70,125,61,98,
    153,93,228,180,209,254,237,52,
    188,47,10,156,159,159,215,94,
    107,110,46,108,219,126,100,59
];

const C = [
    234,127,229,246,253,194,202,157,
    247,162,63,75,175,155,83,251,
    75,243,253,123,255,99,56,251,
    212,157,219,219,254,195,159,245
];

function parseCNF(source) {
    const comments = [];
    const clauses = [];
    let variables;
    let declared;
    let clause = [];

    for (const line of source.split(/\r?\n/)) {
        const s = line.trim();

        if (!s) continue;

        if (s.startsWith("c ")) {
            comments.push(s);
        } else if (s.startsWith("p cnf ")) {
            [, , variables, declared] = s.split(/\s+/);
            variables = Number(variables);
            declared = Number(declared);
        } else {
            for (const token of s.split(/\s+/)) {
                const literal = Number(token);

                if (literal === 0) {
                    clauses.push(clause);
                    clause = [];
                } else {
                    clause.push(literal);
                }
            }
        }
    }

    if (clause.length || clauses.length !== declared) {
        throw new Error("Invalid DIMACS CNF");
    }

    return { variables, clauses, comments };
}

const branch = parseCNF(
    fs.readFileSync("chnk_branch.cnf", "utf8")
);

const base85 = parseCNF(
    fs.readFileSync("els_elihu3tz_base85.cnf", "utf8")
);

const clauses = [...branch.clauses];

for (const clause of base85.clauses) {
    clauses.push(
        clause.map(literal =>
            Math.sign(literal) *
            (Math.abs(literal) + branch.variables)
        )
    );
}

const offset = branch.variables + base85.variables;

for (let i = 0; i < 256; i++) {
    const a = offset + i + 1;
    const b = offset + 256 + i + 1;
    const c = offset + 512 + i + 1;

    const byte = Math.floor(i / 8);
    const bit = i % 8;

    clauses.push([a, c]);
    clauses.push([b, c]);
    clauses.push([-a, -b, -c]);

    clauses.push([(A[byte] >> bit) & 1 ? a : -a]);
    clauses.push([(B[byte] >> bit) & 1 ? b : -b]);
    clauses.push([(C[byte] >> bit) & 1 ? c : -c]);
}

const cnf = String.raw`c root=${root}
c env=${env}
c FRAME=CHNK
c ENCODING=BASE85
c RELATION=NAND
c SOURCE=chnk_branch.cnf offset=0
${branch.comments.join("\n")}
c SOURCE=els_elihu3tz_base85.cnf offset=${branch.variables}
${base85.comments.join("\n")}
c NAND_A=${offset + 1}..${offset + 256}
c NAND_B=${offset + 257}..${offset + 512}
c NAND_C=${offset + 513}..${offset + 768}
p cnf ${offset + 768} ${clauses.length}
${clauses.map(c => c.join(" ") + " 0").join("\n")}
`;

process.stdout.write(cnf);