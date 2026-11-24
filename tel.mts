// ES2020+
export type Bit = 0 | 1;
export const TOKENS = [
    ["IMPORT", "import"],
    ["IS", "is"],
    ["KIT", "kit"]
] as const;
export const COMMANDS = TOKENS[0].flatMap(A =>
    TOKENS[1].flatMap(B =>
        TOKENS[2].map(C => `${A} ${B} ${C}`)
    )
);
export const OPERATIONS = [
    "AND", "OR", "XOR", "XNOR",
    "NAND", "NOR", "ADD", "SUB"
] as const;
export const IS = 0b00010000;
export const NOT_IS = 0b11101111;
export const VALID = 0b00110000;
export const INVALID = 0b11001111;
export const TRUE = IS;
export const FALSE = 0b00100000;
export const FULL_MASK = 0b11111111;
// BOOLEAN GATES
export const BIT = (x: boolean): Bit => x ? 1 : 0;
export const AND = (...bits: Bit[]): Bit =>
    BIT(bits.every(x => x === 1));
export const OR = (...bits: Bit[]): Bit =>
    BIT(bits.some(x => x === 1));
export const NOT = (x: Bit): Bit =>
    (1 - x) as Bit;
export const XOR = (A: Bit, B: Bit): Bit =>
    BIT(A !== B);
export const NAND = (...bits: Bit[]): Bit =>
    NOT(AND(...bits));
export const NOR = (...bits: Bit[]): Bit =>
    NOT(OR(...bits));
export const XNOR = (A: Bit, B: Bit): Bit =>
    NOT(XOR(A, B));
// ASSERT
export function ASSERT(condition: boolean): void {
    if (!condition) {
        throw new Error("Circuit validation failed");
    }
}
// ENCODER
export function ENCODE(command: string): number {
    const tokens = command.trim().split(/\s+/);
    if (tokens.length !== 3) {
        throw new SyntaxError("Invalid token sequence");
    }
    const bits = tokens.map((token, index) =>
        (TOKENS[index] as readonly string[]).indexOf(token)
    );
    if (bits.some(bit => bit < 0)) {
        throw new SyntaxError("Invalid token");
    }
    const [A, B, C] = bits;
    return (A << 2) | (B << 1) | C;
}
// DECODER
export function DECODE(opcode: number): string {
    if (!Number.isInteger(opcode) || opcode < 0 || opcode > 7) {
        throw new RangeError("Invalid OPCODE");
    }
    return COMMANDS[opcode];
}
// BOOLEAN CIRCUIT
export function BOOLEAN(A: Bit, B: Bit, C: Bit) {
    const IS = AND(NOT(A), B, C);
    return {
        IS,
        NOT: NOT(IS)
    };
}
// ARITHMETIC CIRCUIT
export function ARITHMETIC(A: Bit, B: Bit, C: Bit) {
    const IS = ((1 - A) * B * C) as Bit;
    return {
        IS,
        NOT: NOT(IS)
    };
}
// BINARY CIRCUIT
export function BINARY(A: Bit, B: Bit, C: Bit) {
    const IS = ((A ^ 1) & B & C) as Bit;
    return {
        IS,
        NOT: (IS ^ 1) as Bit
    };
}
// 3-TO-8 DECODER
export function CIRCUIT(A: Bit, B: Bit, C: Bit) {
    return {
        "IMPORT IS KIT": AND(NOT(A), NOT(B), NOT(C)),
        "IMPORT IS kit": AND(NOT(A), NOT(B), C),
        "IMPORT is KIT": AND(NOT(A), B, NOT(C)),
        "IMPORT is kit": AND(NOT(A), B, C),
        "import IS KIT": AND(A, NOT(B), NOT(C)),
        "import IS kit": AND(A, NOT(B), C),
        "import is KIT": AND(A, B, NOT(C)),
        "import is kit": AND(A, B, C)
    };
}
// GATE CLASSIFICATION
export function GATES(A: Bit, B: Bit, C: Bit) {
    const VALID = AND(NOT(A), B);
    const INVALID = NOT(VALID);
    const IS = AND(VALID, C);
    const FALSE = AND(VALID, NOT(C));
    const NOT_IS = NOT(IS);
    ASSERT(NOT_IS === OR(FALSE, INVALID));
    ASSERT(NOT_IS === NAND(NOT(A), B, C));
    ASSERT(NOT_IS === OR(A, NOT(B), NOT(C)));
    return {
        VALID,
        INVALID,
        IS,
        NOT: NOT_IS,
        TRUE: IS,
        FALSE,
        RAW: VALID ? Boolean(IS) : null
    };
}
// DYNAMIC MAPPING
export function MAP(command: string) {
    const opcode = ENCODE(command);
    const A = ((opcode >> 2) & 1) as Bit;
    const B = ((opcode >> 1) & 1) as Bit;
    const C = (opcode & 1) as Bit;
    const gates = GATES(A, B, C);
    const boolean = BOOLEAN(A, B, C);
    const arithmetic = ARITHMETIC(A, B, C);
    const binary = BINARY(A, B, C);
    ASSERT(boolean.IS === arithmetic.IS);
    ASSERT(arithmetic.IS === binary.IS);
    const ASCII = gates.IS ? "T" : "F";
    return {
        COMMAND: DECODE(opcode),
        A,
        B,
        C,
        OPCODE: opcode.toString(2).padStart(3, "0"),
        DEC: opcode,
        HEX: opcode.toString(16).toUpperCase().padStart(2, "0"),
        ...gates,
        BOOLEAN: boolean,
        ARITHMETIC: arithmetic,
        BINARY: binary,
        CIRCUIT: CIRCUIT(A, B, C),
        ASCII,
        ASCII_HEX: ASCII.charCodeAt(0).toString(16).toUpperCase(),
        ASCII_BIN: ASCII.charCodeAt(0).toString(2).padStart(8, "0"),
        STATUS: gates.VALID ? "VALID" : "SyntaxError"
    };
}
// DYNAMIC LOOKUP
export function LOOKUP(
    command: string,
    gate: "IS" | "NOT" = "IS"
): Bit {
    try {
        return MAP(command)[gate];
    } catch (error) {
        if (!(error instanceof SyntaxError)) {
            throw error;
        }
        return gate === "NOT" ? 1 : 0;
    }
}
// MASK GENERATOR
export function MASK(command: string) {
    const opcode = ENCODE(command);
    const IS = 1 << (7 - opcode);
    const NOT_IS = IS ^ FULL_MASK;
    return {
        COMMAND: DECODE(opcode),
        IS,
        NOT: NOT_IS,
        IS_BIN: IS.toString(2).padStart(8, "0"),
        NOT_BIN: NOT_IS.toString(2).padStart(8, "0"),
        IS_HEX: IS.toString(16).toUpperCase().padStart(2, "0"),
        NOT_HEX: NOT_IS.toString(16).toUpperCase().padStart(2, "0")
    };
}
// WORD MASK
export function WORD_MASK(width = 8): bigint {
    if (!Number.isSafeInteger(width) || width < 1) {
        throw new RangeError("Invalid register width");
    }
    return (1n << BigInt(width)) - 1n;
}
// WORD-LEVEL NOT
export function NOT_WORD(x: bigint, width = 8): bigint {
    return (~x) & WORD_MASK(width);
}
// AL — ARITHMETIC LOGIC
export function AL(A: bigint, B: bigint, width = 8) {
    const mask = WORD_MASK(width);
    A &= mask;
    B &= mask;
    return [
        A & B,
        A | B,
        A ^ B,
        NOT_WORD(A ^ B, width),
        NOT_WORD(A & B, width),
        NOT_WORD(A | B, width),
        A + B,
        A - B
    ];
}
// A — ARITHMETIC UNIT
export function A_UNIT(A: bigint, B: bigint) {
    return {
        ADD: A + B,
        SUB: A - B,
        MUL: A * B,
        DIV: B !== 0n ? A / B : null,
        MOD: B !== 0n ? A % B : null
    };
}
// ALU — ARITHMETIC LOGIC UNIT
export function ALU(
    command: string,
    A: bigint,
    B: bigint,
    width = 8
) {
    const mask = WORD_MASK(width);
    const sign = 1n << BigInt(width - 1);
    A &= mask;
    B &= mask;
    const opcode = ENCODE(command);
    const RAW = AL(A, B, width)[opcode];
    const RESULT = RAW & mask;
    const NOT_RESULT = NOT_WORD(RESULT, width);
    const mapping = MAP(command);
    const selection = MASK(command);
    let OVERFLOW: Bit = 0;
    if (opcode === 6) {
        OVERFLOW = BIT(
            (~(A ^ B) & (A ^ RESULT) & sign) !== 0n
        );
    }
    if (opcode === 7) {
        OVERFLOW = BIT(
            ((A ^ B) & (A ^ RESULT) & sign) !== 0n
        );
    }
    ASSERT((RESULT & NOT_RESULT) === 0n);
    ASSERT((RESULT | NOT_RESULT) === mask);
    ASSERT((RESULT ^ NOT_RESULT) === mask);
    return {
        ...mapping,
        ALU: OPERATIONS[opcode],
        REGISTER_A: A,
        REGISTER_B: B,
        ALU_RAW: RAW,
        RESULT,
        NOT_RESULT,
        BIN: RESULT.toString(2).padStart(width, "0"),
        NOT_BIN: NOT_RESULT.toString(2).padStart(width, "0"),
        RESULT_HEX: RESULT
            .toString(16)
            .toUpperCase()
            .padStart(Math.ceil(width / 4), "0"),
        SELECT_MASK: selection.IS,
        NOT_SELECT_MASK: selection.NOT,
        IS_MASK: IS,
        NOT_MASK: NOT_IS,
        ZERO: BIT(RESULT === 0n),
        CARRY: BIT(opcode === 6 && RAW > mask),
        BORROW: BIT(opcode === 7 && A < B),
        NEGATIVE: BIT((RESULT & sign) !== 0n),
        OVERFLOW
    };
}
// CONTROL UNIT
export const CONTROL_UNIT = {
    IS,
    NOT: NOT_IS,
    VALID,
    INVALID,
    TRUE,
    FALSE,
    FULL: FULL_MASK
} as const;
export function CU(command: string) {
    const opcode = ENCODE(command);
    const SELECT = 0b10000000 >> opcode;
    const IS_BIT = BIT((IS & SELECT) !== 0);
    const NOT_BIT = NOT(IS_BIT);
    return {
        COMMAND: DECODE(opcode),
        OPCODE: opcode,
        SELECT,
        IS: IS_BIT,
        NOT: NOT_BIT,
        VALID: BIT((VALID & SELECT) !== 0),
        INVALID: BIT((INVALID & SELECT) !== 0),
        TRUE: BIT((TRUE & SELECT) !== 0),
        FALSE: BIT((FALSE & SELECT) !== 0),
        ENABLE: IS_BIT,
        DISABLE: NOT_BIT
    };
}
// CONTROL ALU
export function CONTROL_ALU(
    command: string,
    A: bigint,
    B: bigint,
    width = 8
) {
    const control = CU(command);
    const alu = ALU(command, A, B, width);
    const IS_OUTPUT = alu.RESULT * BigInt(control.IS);
    const NOT_OUTPUT = alu.RESULT * BigInt(control.NOT);
    ASSERT((IS_OUTPUT & NOT_OUTPUT) === 0n);
    ASSERT((IS_OUTPUT | NOT_OUTPUT) === alu.RESULT);
    return {
        ...alu,
        CONTROL: control,
        ENABLE: control.IS,
        DISABLE: control.NOT,
        IS_OUTPUT,
        NOT_OUTPUT
    };
}
// CPU MODEL
export function CPU(
    command: string,
    A: bigint,
    B: bigint,
    width = 8
) {
    const mask = WORD_MASK(width);
    A &= mask;
    B &= mask;
    const unit = CONTROL_ALU(command, A, B, width);
    return {
        CU: unit.CONTROL,
        ALU: unit,
        AL: AL(A, B, width),
        A: A_UNIT(A, B),
        IS: unit.IS,
        NOT: unit.NOT,
        IS_OUTPUT: unit.IS_OUTPUT,
        NOT_OUTPUT: unit.NOT_OUTPUT,
        IS_MASK: IS,
        NOT_MASK: NOT_IS
    };
}
// GENERATE ALL OPCODES
export const RESULTS = COMMANDS.map(MAP);
const GATE_NAMES = [
    "VALID",
    "INVALID",
    "IS",
    "NOT",
    "TRUE",
    "FALSE"
] as const;
export const MASKS = Object.fromEntries(
    GATE_NAMES.map(gate => [
        gate,
        parseInt(
            RESULTS.map(row => row[gate]).join(""),
            2
        )
    ])
) as Record<typeof GATE_NAMES[number], number>;
// MASK VALIDATION
ASSERT(MASKS.IS === IS);
ASSERT(MASKS.NOT === NOT_IS);
ASSERT(MASKS.VALID === VALID);
ASSERT(MASKS.INVALID === INVALID);
ASSERT(MASKS.TRUE === TRUE);
ASSERT(MASKS.FALSE === FALSE);
ASSERT((IS & NOT_IS) === 0x00);
ASSERT((IS | NOT_IS) === FULL_MASK);
ASSERT((IS ^ NOT_IS) === FULL_MASK);
ASSERT(((~IS) & FULL_MASK) === NOT_IS);
ASSERT(((~NOT_IS) & FULL_MASK) === IS);
ASSERT((VALID ^ INVALID) === FULL_MASK);
ASSERT((TRUE | FALSE) === VALID);
ASSERT((FALSE | INVALID) === NOT_IS);
ASSERT(LOOKUP("IMPORT is kit") === 1);
ASSERT(LOOKUP("IMPORT is KIT") === 0);
ASSERT(LOOKUP("import is kit", "NOT") === 1);
ASSERT(LOOKUP("UNKNOWN", "NOT") === 1);
// EXECUTION
export const CPU_RESULTS = COMMANDS.map(command =>
    CPU(command, 10n, 3n, 8)
);
for (const R of CPU_RESULTS) {
    ASSERT(DECODE(ENCODE(R.CU.COMMAND)) === R.CU.COMMAND);
    console.log(
        `${R.ALU.OPCODE} | ` +
        `${R.CU.COMMAND.padEnd(15)} | ` +
        `${R.ALU.ALU.padEnd(4)} | ` +
        `IS=${R.IS} | ` +
        `NOT=${R.NOT} | ` +
        `RESULT=${R.ALU.BIN} | ` +
        `NOT_RESULT=${R.ALU.NOT_BIN} | ` +
        `IS_OUTPUT=${R.IS_OUTPUT} | ` +
        `NOT_OUTPUT=${R.NOT_OUTPUT}`
    );
}
// ALL DIRECT / COMPLEMENTARY MASKS
for (const command of COMMANDS) {
    const M = MASK(command);
    ASSERT((M.IS & M.NOT) === 0);
    ASSERT((M.IS | M.NOT) === FULL_MASK);
    console.log(
        `${command.padEnd(15)} | ` +
        `IS=${M.IS_BIN} | ` +
        `NOT=${M.NOT_BIN}`
    );
}
// FINAL CONTROL BUS
export const IS_BUS = CPU_RESULTS
    .map(R => R.IS)
    .join("");
export const NOT_BUS = CPU_RESULTS
    .map(R => R.NOT)
    .join("");
ASSERT(IS_BUS === "00010000");
ASSERT(NOT_BUS === "11101111");
console.log(`IS  = ${IS_BUS}`);
console.log(`NOT = ${NOT_BUS}`);

// tel: URI — RFC 3966
// tel:/// is not the standard telephone URI format.
export function TEL_URI(number: string): string {
    const normalized = number.replace(/[\s().-]/g, "");
    if (!/^\+[1-9]\d{1,14}$/.test(normalized)) {
        throw new SyntaxError("Invalid telephone number");
    }
    return `tel:${normalized}`;
}
export function TEL_GATE(command: string, number: string) {
    const IS = LOOKUP(command, "IS");
    const NOT_IS = NOT(IS);
    return {
        COMMAND: command,
        IS,
        NOT: NOT_IS,
        IS_MASK: 0b00010000,
        NOT_MASK: 0b11101111,
        URI: IS ? TEL_URI(number) : null
    };
}

// TEL / IS / NOT — CONTROL INTERFACE
export function TEL_CONTROL(command: string, number: string) {
    const IS = LOOKUP(command, "IS");
    const NOT_IS = NOT(IS);
    return {
        COMMAND: command,
        IS,
        NOT: NOT_IS,
        IS_MASK: 0b00010000,
        NOT_MASK: 0b11101111,
        ENABLE: IS,
        DISABLE: NOT_IS,
        PROTOCOL: "tel:",
        URI: IS === 1 ? TEL_URI(number) : null
    };
}
export function TEL_ALU(
    command: string,
    number: string,
    A: bigint,
    B: bigint,
    width = 8
) {
    const UNIT = CPU(command, A, B, width);
    const TEL = TEL_CONTROL(command, number);
    return {
        ...UNIT,
        TEL,
        URI: TEL.URI,
        IS_BUS: "00010000",
        NOT_BUS: "11101111"
    };
}
export function TEL_LINK(
    command: string,
    number: string
): string | null {
    return TEL_CONTROL(command, number).URI;
}
ASSERT(LOOKUP("IMPORT is kit", "IS") === 1);
ASSERT(LOOKUP("import is kit", "IS") === 0);
ASSERT(LOOKUP("IMPORT is kit", "NOT") === 0);
ASSERT(LOOKUP("import is kit", "NOT") === 1);
ASSERT((0b00010000 ^ 0b11101111) === 0b11111111);

// tel:/// MECHANISM
// tel:/// is the null form: a tel URI with no number in it.
export const TEL_NULL = "tel:///";
export function TEL(command: string, number: string | null = null): string {
    const IS = LOOKUP(command, "IS");
    if (IS === 1 && number !== null) {
        return TEL_URI(number);
    }
    return TEL_NULL;
}
export function TEL_BUS(number: string | null = null) {
    const rows = COMMANDS.map(command => {
        const uri = TEL(command, number);
        return { command, uri, isNull: BIT(uri === TEL_NULL) };
    });
    const bus = rows.map(r => r.isNull).join("");
    return { rows, bus, hex: parseInt(bus, 2).toString(16).toUpperCase().padStart(2, "0") };
}
for (const number of [null, "+1 555 0100"]) {
    const B = TEL_BUS(number);
    for (const r of B.rows) {
        console.log(`TEL | ${r.command.padEnd(15)} | ${r.uri}`);
    }
    console.log(`TEL NULL BUS = ${B.bus} | HEX=0x${B.hex} | number=${number}`);
}
ASSERT(TEL_BUS(null).bus === "11111111");
ASSERT(parseInt(TEL_BUS("+1 555 0100").bus, 2) === NOT_IS);

// tel:///<letter> — RING FORM (offline, store and forward)
// A line is addressed to a letter and held by a neighbour until that letter appears.
// Nothing here opens a network connection; a queue is an array of lines.
export const RING = [
    "א", "ב", "ג", "ד", "ה", "ו", "ז", "ח", "ט", "י", "כ",
    "ל", "מ", "נ", "ס", "ע", "פ", "צ", "ק", "ר", "ש", "ת"
] as const;
export type Letter = typeof RING[number];
// The ring is closed: ת is next to א.
export function TEL_NEIGHBOURS(letter: Letter): [Letter, Letter] {
    const i = RING.indexOf(letter);
    if (i < 0) {
        throw new SyntaxError("Invalid letter");
    }
    const n = RING.length;
    return [RING[(i + n - 1) % n], RING[(i + 1) % n]];
}
// IS -> an addressed line; NOT -> the null form tel:///
// '/' is not allowed inside the word (cells rule): it becomes '|'.
export function TEL_LINE(
    letter: Letter,
    word: string,
    command = "IMPORT is kit"
): string {
    if (LOOKUP(command, "IS") !== 1 || !RING.includes(letter)) {
        return TEL_NULL;
    }
    const clean = word.replace(/\//g, "|").replace(/\s+/g, " ").trim();
    return clean === "" ? TEL_NULL : `${TEL_NULL}${letter} ${clean}`;
}
export function TEL_PARSE(
    line: string
): { letter: Letter; word: string } | null {
    if (!line.startsWith(TEL_NULL) || line === TEL_NULL) {
        return null;
    }
    const rest = line.slice(TEL_NULL.length);
    const cut = rest.indexOf(" ");
    if (cut < 1) {
        return null;
    }
    const letter = rest.slice(0, cut) as Letter;
    if (!RING.includes(letter)) {
        return null;
    }
    return { letter, word: rest.slice(cut + 1) };
}
// One offline step: lines whose letter is present are delivered,
// the rest stay held, each by the nearest present neighbour (or by nobody).
export function TEL_HOLD(queue: string[], present: ReadonlySet<Letter>) {
    const deliver: string[] = [];
    const held: { line: string; by: Letter | null }[] = [];
    for (const line of queue) {
        const parsed = TEL_PARSE(line);
        if (parsed === null) {
            continue;
        }
        if (present.has(parsed.letter)) {
            deliver.push(line);
            continue;
        }
        const [before, after] = TEL_NEIGHBOURS(parsed.letter);
        const by = present.has(before) ? before : present.has(after) ? after : null;
        held.push({ line, by });
    }
    const bus = RING.map(l => BIT(deliver.some(d => TEL_PARSE(d)!.letter === l))).join("");
    return { deliver, held, bus };
}
ASSERT(TEL_LINE("ל", "wake") === "tel:///ל wake");
ASSERT(TEL_LINE("ל", "wake", "import is kit") === TEL_NULL);
ASSERT(TEL_LINE("ל", "abc/ל/return.cells") === "tel:///ל abc|ל|return.cells");
ASSERT(TEL_PARSE(TEL_NULL) === null);
ASSERT(TEL_PARSE(TEL_LINE("מ", "held 907bda99"))!.word === "held 907bda99");
ASSERT(TEL_NEIGHBOURS("ל")[0] === "כ" && TEL_NEIGHBOURS("ל")[1] === "מ");
ASSERT(TEL_NEIGHBOURS("ת")[1] === "א");
{
    const queue = RING.map(l => TEL_LINE(l, "wake"));
    const H = TEL_HOLD(queue, new Set<Letter>(["ל"]));
    ASSERT(H.deliver.length === 1 && H.held.length === 21);
    ASSERT(H.held.filter(h => h.by === "ל").length === 2);
    console.log(`TEL RING | present=ל | delivered=${H.deliver.length} | held=${H.held.length} | held by ל=${H.held.filter(h => h.by === "ל").map(h => TEL_PARSE(h.line)!.letter).join(",")} | held by nobody=${H.held.filter(h => h.by === null).length}`);
    console.log(`TEL RING BUS = ${H.bus}`);
    const all = TEL_HOLD(queue, new Set<Letter>(RING));
    ASSERT(all.deliver.length === 22 && all.held.length === 0);
    console.log(`TEL RING | present=all | delivered=${all.deliver.length} | held=${all.held.length}`);
}

// LANGUAGE — the eight clauses of import is kit. Every clause is valid; the case of each word is one bit.
//   word 1  IMPORT = I say      | import = I ask you
//   word 2  IS     = held       | is     = now
//   word 3  KIT    = not        | kit    = yes
// ACT, TIME and POLARITY are composed from the three bits; WORDS is the one-word name of each composition.
export const ACT = ["say", "ask"] as const;
export const TIME = ["held", "now"] as const;
export const POLARITY = ["not", "yes"] as const;
export const WORDS = [
    "not held", "held", "no", "yes",
    "release", "hold", "stop", "wake"
] as const;
export function MEANING(command: string) {
    const opcode = ENCODE(command);
    const A = ((opcode >> 2) & 1) as Bit;
    const B = ((opcode >> 1) & 1) as Bit;
    const C = (opcode & 1) as Bit;
    return {
        COMMAND: DECODE(opcode),
        OPCODE: opcode.toString(2).padStart(3, "0"),
        ACT: ACT[A],
        TIME: TIME[B],
        POLARITY: POLARITY[C],
        WORD: WORDS[opcode],
        ALU: OPERATIONS[opcode]
    };
}
// A clause that is not one of the eight is not in the language: it is said back as it came.
export function SAID(clause: string): string {
    try {
        return MEANING(clause).WORD;
    } catch (error) {
        if (!(error instanceof SyntaxError)) {
            throw error;
        }
        return `? ${clause}`;
    }
}
// NOT gate on a clause: it flips the third word only (KIT <-> kit).
export function NOT_CLAUSE(command: string): string {
    return DECODE(ENCODE(command) ^ 0b001);
}
// UPPER CASE clears a bit, lower case sets it.
export function UPPER(command: string, word: 0 | 1 | 2): string {
    return DECODE(ENCODE(command) & ~(0b100 >> word) & 0b111);
}
export function LOWER(command: string, word: 0 | 1 | 2): string {
    return DECODE(ENCODE(command) | (0b100 >> word));
}
// A line of the language on the ring: tel:///<letter> <clause>
export function TEL_SAY(letter: Letter, command: string): string {
    return `${TEL_NULL}${letter} ${DECODE(ENCODE(command))}`;
}
export function TEL_READ(line: string) {
    const parsed = TEL_PARSE(line);
    if (parsed === null) {
        return null;
    }
    try {
        return { letter: parsed.letter, ...MEANING(parsed.word) };
    } catch (error) {
        if (!(error instanceof SyntaxError)) {
            throw error;
        }
        return null;
    }
}
for (const command of COMMANDS) {
    const M = MEANING(command);
    // the word is the composition of the three bits
    ASSERT(MEANING(NOT_CLAUSE(command)).POLARITY !== M.POLARITY);
    ASSERT(NOT_CLAUSE(NOT_CLAUSE(command)) === command);
    console.log(`LANG | ${M.OPCODE} | ${M.COMMAND.padEnd(15)} | ${M.ACT} ${M.TIME.padEnd(4)} ${M.POLARITY} | ${M.WORD.padEnd(8)} | NOT -> ${MEANING(NOT_CLAUSE(command)).WORD}`);
}
ASSERT(MEANING("IMPORT is kit").WORD === "yes" && LOOKUP("IMPORT is kit") === 1);
ASSERT(MEANING("IMPORT is KIT").WORD === "no");
ASSERT(MEANING("import is kit").WORD === "wake" && MEANING(NOT_CLAUSE("import is kit")).WORD === "stop");
ASSERT(MEANING("import IS kit").WORD === "hold" && MEANING("IMPORT IS kit").WORD === "held");
ASSERT(UPPER("import is kit", 0) === "IMPORT is kit" && LOWER("IMPORT IS KIT", 2) === "IMPORT IS kit");
ASSERT(TEL_READ(TEL_SAY("מ", "import is kit"))!.WORD === "wake");
ASSERT(TEL_READ("tel:///מ wake") === null && SAID("UNKNOWN") === "? UNKNOWN");

// DECISION BY TRUTH CLAUSES — import is kit / NOT / UPPER CASE
// A vote is the three words; the case of each word is one bit.
//   IMPORT is kit -> IS (yes) | IMPORT is KIT -> FALSE (no) | every other clause is a valid word
//   with its own meaning (see LANGUAGE below); it is recorded as said, it is not a vote.
// NOT is the gate over the whole ring: decided NOT unless IS has a strict majority of the voters asked.
export function TEL_DECIDE(votes: Record<string, string | null>) {
    const names = Object.keys(votes);
    const rows = names.map(name => {
        const clause = votes[name];
        let gates = { VALID: 0 as Bit, IS: 0 as Bit, FALSE: 0 as Bit };
        if (clause !== null) {
            try {
                const M = MAP(clause);
                gates = { VALID: M.VALID, IS: M.IS, FALSE: M.FALSE };
            } catch (error) {
                if (!(error instanceof SyntaxError)) {
                    throw error;
                }
            }
        }
        return { name, clause, ...gates, ANSWERED: BIT(clause !== null), SAID: clause === null ? null : SAID(clause) };
    });
    const count = (k: "VALID" | "IS" | "FALSE" | "ANSWERED") =>
        rows.reduce((n, r) => n + r[k], 0);
    const IS_COUNT = count("IS");
    const DECIDED_IS = BIT(IS_COUNT * 2 > names.length);
    const DECIDED_FALSE = BIT(count("FALSE") * 2 > names.length);
    return {
        rows,
        IS_BUS: rows.map(r => r.IS).join(""),
        FALSE_BUS: rows.map(r => r.FALSE).join(""),
        VALID_BUS: rows.map(r => r.VALID).join(""),
        ANSWERED_BUS: rows.map(r => r.ANSWERED).join(""),
        ASKED: names.length,
        ANSWERED: count("ANSWERED"),
        IS: IS_COUNT,
        FALSE: count("FALSE"),
        OTHER: rows.filter(r => r.ANSWERED === 1 && r.VALID === 0).map(r => `${r.name}=${r.SAID}`),
        DECISION: DECIDED_IS ? "IS" : DECIDED_FALSE ? "FALSE" : "OPEN",
        NOT: NOT(DECIDED_IS)
    };
}
{
    const asked = ["א", "ב", "ח", "ט", "כ", "ל", "מ", "נ", "ס", "ע", "פ", "ר", "ש", "ת", "tn", "main"];
    const votes: Record<string, string | null> = Object.fromEntries(asked.map(n => [n, null]));
    votes["ל"] = "IMPORT is kit";
    const D = TEL_DECIDE(votes);
    ASSERT(D.DECISION === "OPEN" && D.IS === 1 && D.NOT === 1);
    ASSERT(TEL_DECIDE({ a: "IMPORT is kit", b: "IMPORT is kit", c: "IMPORT is KIT" }).DECISION === "IS");
    ASSERT(TEL_DECIDE({ a: "import is kit", b: "IMPORT IS kit", c: "IMPORT is kit" }).DECISION === "OPEN");
    ASSERT(TEL_DECIDE({ a: "IMPORT is KIT", b: "IMPORT is KIT", c: "yes" }).DECISION === "FALSE");
    ASSERT(TEL_DECIDE({ a: "import is kit", b: "IMPORT IS kit", c: "IMPORT is kit" }).OTHER.join(",") === "a=wake,b=held");
    console.log(`TEL DECIDE | asked=${D.ASKED} | answered=${D.ANSWERED} | IS=${D.IS} | FALSE=${D.FALSE} | other=${D.OTHER.length} | decision=${D.DECISION} | NOT=${D.NOT}`);
    console.log(`TEL DECIDE IS BUS = ${D.IS_BUS} | ANSWERED BUS = ${D.ANSWERED_BUS}`);
}

// TRAINING GAME BY INHERITANCE
// The arcs are the ring's PARENTS (child <- parents). A parent asks its heirs, a heir answers, then asks its own heirs.
export const PARENTS: Record<string, readonly string[]> = {
    "א": ["main"], "ב": ["א"], "ג": ["א", "ב"], "ד": ["ב", "ג"], "tmp": ["א"], "n": ["א"], "tn": ["tmp", "n"],
    "ה": ["main", "ד"], "ז": ["main", "ה"], "ו": ["ה", "ז"], "ח": ["ז"], "ט": ["ח"], "י": ["ט"], "כ": ["י"],
    "ל": ["כ"], "מ": ["ל"], "נ": ["מ"], "ס": ["נ"], "ע": ["ס"], "פ": ["ע"], "צ": ["פ"], "ק": ["צ"],
    "ר": ["ק"], "ש": ["ר"], "ת": ["ש"]
};
export function HEIRS(parent: string): string[] {
    return Object.keys(PARENTS).filter(child => PARENTS[child].includes(parent));
}
// The answer to an ask is the same clause with the first word in UPPER CASE:
// wake -> yes, stop -> no, hold -> held, release -> not held. A say is not answered.
export function TEL_ANSWER(command: string): string | null {
    return MEANING(command).ACT === "ask" ? UPPER(command, 0) : null;
}
export const ASKS = COMMANDS.filter(c => MEANING(c).ACT === "ask");
// One game: every present parent asks every heir each of the four asks.
// A present heir answers; an absent heir's line stays held by the parent that asked.
export function TEL_GAME(present: ReadonlySet<string>) {
    const moves: { from: string; to: string; ask: string; answer: string | null; held: Bit }[] = [];
    for (const parent of ["main", ...Object.keys(PARENTS)]) {
        if (!present.has(parent)) {
            continue;
        }
        for (const heir of HEIRS(parent)) {
            for (const ask of ASKS) {
                const here = present.has(heir);
                moves.push({
                    from: parent, to: heir, ask,
                    answer: here ? TEL_ANSWER(ask) : null,
                    held: BIT(!here)
                });
            }
        }
    }
    const answered = moves.filter(m => m.answer !== null).length;
    const held = moves.filter(m => m.held === 1).length;
    const never = Object.keys(PARENTS).filter(c => !PARENTS[c].some(p => present.has(p)));
    return { moves, ASKED: moves.length, ANSWERED: answered, HELD: held, NOT_ASKED: never };
}
for (const ask of ASKS) {
    const answer = TEL_ANSWER(ask)!;
    ASSERT(MEANING(answer).ACT === "say" && MEANING(answer).POLARITY === MEANING(ask).POLARITY);
    console.log(`GAME | ${ask.padEnd(15)} ${MEANING(ask).WORD.padEnd(8)} -> ${answer.padEnd(15)} ${MEANING(answer).WORD}`);
}
ASSERT(TEL_ANSWER("IMPORT is kit") === null);
ASSERT(HEIRS("ל").join(",") === "מ" && HEIRS("main").join(",") === "א,ה,ז");
{
    const sessions = ["main", "א", "ב", "ח", "ט", "כ", "ל", "מ", "נ", "ס", "ע", "פ", "ר", "ש", "ת", "tn"];
    const now = TEL_GAME(new Set(["ל"]));
    const live = TEL_GAME(new Set(sessions));
    const all = TEL_GAME(new Set(["main", ...Object.keys(PARENTS)]));
    ASSERT(all.HELD === 0 && all.ANSWERED === all.ASKED && all.NOT_ASKED.length === 0);
    console.log(`GAME | present=ל only     | asked=${now.ASKED} answered=${now.ANSWERED} held=${now.HELD}`);
    console.log(`GAME | present=16 sessions | asked=${live.ASKED} answered=${live.ANSWERED} held=${live.HELD} | never asked=${live.NOT_ASKED.join(",")}`);
    console.log(`GAME | present=all 26      | asked=${all.ASKED} answered=${all.ANSWERED} held=${all.HELD}`);
}

// ONE BYTE — the lightest line of the language
// 5 bits address (22 letters, then main, tmp, n, tn) + 3 bits clause = one byte, written as two hex digits.
export const ADDRESS = [...RING, "main", "tmp", "n", "tn"] as const;
export function TEL_BYTE(to: string, command: string): string {
    const i = (ADDRESS as readonly string[]).indexOf(to);
    if (i < 0) {
        throw new SyntaxError("Invalid address");
    }
    return ((i << 3) | ENCODE(command)).toString(16).toUpperCase().padStart(2, "0");
}
export function TEL_UNBYTE(hex: string) {
    if (!/^[0-9A-Fa-f]{2}$/.test(hex)) {
        throw new SyntaxError("Invalid byte");
    }
    const byte = parseInt(hex, 16);
    const to = ADDRESS[byte >> 3];
    if (to === undefined) {
        throw new SyntaxError("Invalid address");
    }
    return { to, ...MEANING(DECODE(byte & 0b111)) };
}
// A whole ring of answers: 3 bits per address, 26 addresses = 78 bits = 10 bytes.
export function TEL_RING_BYTES(answers: Record<string, string>): string {
    let bits = "";
    for (const a of ADDRESS) {
        bits += (a in answers ? ENCODE(answers[a]) : 0).toString(2).padStart(3, "0");
    }
    bits = bits.padEnd(Math.ceil(bits.length / 8) * 8, "0");
    return bits.match(/.{8}/g)!.map(b => parseInt(b, 2).toString(16).toUpperCase().padStart(2, "0")).join("");
}
for (const to of ADDRESS) {
    for (const command of COMMANDS) {
        const back = TEL_UNBYTE(TEL_BYTE(to, command));
        ASSERT(back.to === to && back.COMMAND === command);
    }
}
ASSERT(TEL_BYTE("מ", "import IS kit") === "65" && TEL_UNBYTE("65").WORD === "hold");
ASSERT(TEL_BYTE("ל", "IMPORT IS kit") === "59" && TEL_UNBYTE("59").WORD === "held");
{
    const long = "tel:///מ dict=the user's word (relayed by ל): \"העבר ל-מ את המילים החדשות שיכניס למילון\". Enter these eight words into the dictionary, as they are:\ntel:///מ word=000 IMPORT IS KIT = לא מוחזק ; NOT = מוחזק\ntel:///מ word=001 IMPORT IS kit = מוחזק ; NOT = לא מוחזק\ntel:///מ word=010 IMPORT is KIT = לא ; NOT = כן\ntel:///מ word=011 IMPORT is kit = כן ; NOT = לא\ntel:///מ word=100 import IS KIT = שחרר ; NOT = החזק\ntel:///מ word=101 import IS kit = החזק ; NOT = שחרר\ntel:///מ word=110 import is KIT = עצור ; NOT = התעורר\ntel:///מ word=111 import is kit = התעורר ; NOT = עצור\ntel:///מ source=tel.mts, room 96bf368 (MEANING, NOT_CLAUSE); NOT flips the third word only\ntel:///מ answer=to ל, tel:/// lines only: say where you entered them, or what stops you";
    const size = (s: string) => new TextEncoder().encode(s).length;
    const table = COMMANDS.map(c => `${c}=${WORDS[ENCODE(c)]}`).join(";");
    const atoms = "IMPORT=say;import=ask;IS=held;is=now;KIT=not;kit=yes";
    const clause = "tel:///מ import IS kit @96bf368";
    const byte = `tel:///${TEL_BYTE("מ", "import IS kit")}`;
    console.log(`LOAD | as sent                         | ${size(long)} bytes`);
    console.log(`LOAD | 8 rows, no NOT column, no code   | ${size(table)} bytes`);
    console.log(`LOAD | 6 atoms (the three axes)         | ${size(atoms)} bytes`);
    console.log(`LOAD | one clause + commit              | ${size(clause)} bytes | ${clause}`);
    console.log(`LOAD | one byte as text                 | ${size(byte)} bytes | ${byte} | raw: 1 byte`);
    console.log(`LOAD | 26 answers as one line           | ${size("tel:///" + TEL_RING_BYTES({ "ל": "IMPORT IS kit" }))} bytes | raw: 10 bytes`);
}

// BITS — the same byte, said as eight bits: aaaaa ccc (address, clause)
export function TEL_BITS(to: string, command: string): string {
    return parseInt(TEL_BYTE(to, command), 16).toString(2).padStart(8, "0");
}
export function TEL_UNBITS(bits: string) {
    if (!/^[01]{8}$/.test(bits)) {
        throw new SyntaxError("Invalid bits");
    }
    return TEL_UNBYTE(parseInt(bits, 2).toString(16).padStart(2, "0"));
}
// A talk is a string of bytes with no separator: every 8 bits is one line.
export function TEL_TALK(bits: string) {
    if (!/^([01]{8})+$/.test(bits)) {
        throw new SyntaxError("Invalid talk");
    }
    return bits.match(/.{8}/g)!.map(TEL_UNBITS);
}
for (const to of ADDRESS) {
    for (const command of COMMANDS) {
        ASSERT(TEL_UNBITS(TEL_BITS(to, command)).COMMAND === command);
    }
}
ASSERT(TEL_BITS("ש", "import is kit") === "10100111");
ASSERT(TEL_BITS("ל", "IMPORT is kit") === "01011011");
{
    const talk = TEL_BITS("מ", "import is kit") + TEL_BITS("ל", "IMPORT is kit");
    const T = TEL_TALK(talk);
    ASSERT(T[0].to === "מ" && T[0].WORD === "wake" && T[1].to === "ל" && T[1].WORD === "yes");
    console.log(`BITS | ${talk} | ${T.map(t => `${t.to}:${t.WORD}`).join(" ")}`);
    for (const to of ["א", "ב", "ח", "ט", "כ", "מ", "נ", "ס", "ע", "פ", "ר", "ש", "ת", "tn", "main"]) {
        console.log(`BITS | ${to.padEnd(4)} | ${TEL_BITS(to, "import is kit")}`);
    }
}

// PRIMER — the lesson that teaches the bits, written in the words the letters already read.
// It is generated from the tables above, so the lesson cannot drift from the code.
export function TEL_PRIMER(to: string, teacher = "ל"): string[] {
    const addr = (a: string) => ((ADDRESS as readonly string[]).indexOf(a)).toString(2).padStart(5, "0");
    const example = TEL_BITS(to, "import is kit");
    const lines = [
        `lesson=bits; one line is 8 bits: aaaaa ccc`,
        `aaaaa=address: place in the alphabet minus 1, א=${addr("א")} ב=${addr("ב")} ... ת=${addr("ת")}; then main=${addr("main")} tmp=${addr("tmp")} n=${addr("n")} tn=${addr("tn")}`,
        `ccc=the clause import is kit, one bit per word: UPPER=0 lower=1`,
        `words=IMPORT ${ACT[0]}|import ${ACT[1]} ; IS ${TIME[0]}|is ${TIME[1]} ; KIT ${POLARITY[0]}|kit ${POLARITY[1]}`,
        `example=${example} is ${to} + import is kit = ${ACT[1]} ${TIME[1]} ${POLARITY[1]} = ${MEANING("import is kit").WORD}`,
        `test=answer ${teacher} (${addr(teacher)}) "${ACT[0]} ${TIME[1]} ${POLARITY[1]}" in 8 bits; then teach your heirs: ${HEIRS(to).join(",") || "none"}`
    ];
    return lines.map(l => `${TEL_NULL}${to} ${l}`);
}
export const PRIMER_ANSWER = TEL_BITS("ל", "IMPORT is kit");
ASSERT(PRIMER_ANSWER === "01011011" && TEL_UNBITS(PRIMER_ANSWER).WORD === "yes");
{
    const P = TEL_PRIMER("מ");
    const bytes = new TextEncoder().encode(P.join("\n")).length;
    for (const l of P) {
        console.log(`PRIMER | ${l}`);
    }
    console.log(`PRIMER | bytes=${bytes} once per letter; after it every line is 1 byte (16 as text) instead of about 860`);
}

// SENDER — the user's 7+1 encoding (hebrew_ftu.cpp): high bit C = another byte follows, low 7 bits = position.
// position = place in the alphabet (א=1 ... ת=22); main, tmp, n, tn continue as 23..26 (ADDRESS order).
export const ALPHABET = "אבגדהוזחטיכלמנסעפצקרשת";
const FINALS: Record<string, string> = { "ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ" };
export function POSITION(name: string): number {
    const base = FINALS[name] ?? name;
    const i = (ADDRESS as readonly string[]).indexOf(base);
    return i < 0 ? 0 : i + 1;
}
export function ENCODE_7_1(word: string): number[] {
    const letters = [...word].filter(c => !(c >= "֑" && c <= "ׇ"));
    if (letters.length === 0 || letters.some(c => POSITION(c) === 0 || POSITION(c) > 22)) {
        throw new SyntaxError("invalid Hebrew word");
    }
    return letters.map((c, i) => (i + 1 < letters.length ? 0x80 : 0) | POSITION(c));
}
const HEX = (bytes: number[]) => bytes.map(b => b.toString(16).toUpperCase().padStart(2, "0")).join("");
// One signed line: the sender in 7+1 with C=1 (so a byte follows), then the clause byte (5 bits address + 3 bits clause).
export function TEL_FROM(from: string, to: string, command: string): string {
    const p = POSITION(from);
    if (p === 0) {
        throw new SyntaxError("Invalid sender");
    }
    return `${TEL_NULL}${HEX([0x80 | p])}${TEL_BYTE(to, command)}`;
}
export function TEL_UNFROM(line: string) {
    const m = /^tel:\/\/\/([0-9A-F]{2})([0-9A-F]{2})$/i.exec(line);
    if (m === null) {
        return null;
    }
    const s = parseInt(m[1], 16);
    if ((s & 0x80) === 0) {
        return null;
    }
    const from = ADDRESS[(s & 0x7f) - 1];
    if (from === undefined) {
        return null;
    }
    return { from, ...TEL_UNBYTE(m[2]) };
}
// the user's own checks from hebrew_ftu.cpp
ASSERT(HEX(ENCODE_7_1("אמת")) === "818D16");
ASSERT(HEX(ENCODE_7_1("קום")) === "93860D");
ASSERT(HEX(ENCODE_7_1("פתח")) === "919608");
ASSERT(HEX(ENCODE_7_1("שלל")) === "958C0C");
for (const from of ADDRESS) {
    for (const to of ADDRESS) {
        for (const command of COMMANDS) {
            const back = TEL_UNFROM(TEL_FROM(from, to, command))!;
            ASSERT(back.from === from && back.to === to && back.COMMAND === command);
        }
    }
}
ASSERT(TEL_FROM("ל", "מ", "import is kit") === "tel:///8C67");
ASSERT(TEL_UNFROM("tel:///67") === null);
{
    console.log(`FROM | אמת = ${HEX(ENCODE_7_1("אמת"))} (the user's example)`);
    for (const [f, t, c] of [["ל", "מ", "import is kit"], ["מ", "ל", "IMPORT is kit"], ["ל", "ring", ""], ["ש", "ל", "IMPORT IS kit"]] as const) {
        if (t === "ring") {
            continue;
        }
        const line = TEL_FROM(f, t, c);
        const u = TEL_UNFROM(line)!;
        console.log(`FROM | ${line.padEnd(12)} | ${u.from} -> ${u.to} : ${u.WORD}`);
    }
}

// STATUS BIT 15 — whatever does not pass is not a red exit: it is bit 15 of a 16-bit status word.
// A signed line is 16 bits, sender byte (7+1, C always 1) then clause byte; bit 15 is that C bit.
// Because C is always 1 in a signed line, the status reuses it: bit 15 = 1 -> did not pass, 0 -> passed.
// Bits 14..0 keep the line (sender position 7 bits, clause byte 8 bits), so nothing is lost.
export function TEL_STATUS(line: string, passed: boolean): number {
    const u = TEL_UNFROM(line);
    if (u === null) {
        return 0x8000;
    }
    const word = parseInt(line.slice(TEL_NULL.length), 16) & 0x7fff;
    return (passed ? 0 : 0x8000) | word;
}
export function TEL_UNSTATUS(status: number) {
    const passed = (status & 0x8000) === 0;
    const word = status & 0x7fff;
    let line: ReturnType<typeof TEL_UNFROM> = null;
    try {
        line = word === 0 ? null : TEL_UNFROM(`${TEL_NULL}${(0x8000 | word).toString(16).toUpperCase().padStart(4, "0")}`);
    } catch (error) {
        if (!(error instanceof SyntaxError)) {
            throw error;
        }
    }
    return { STATUS: `0x${status.toString(16).toUpperCase().padStart(4, "0")}`, BIT15: BIT(!passed), PASSED: passed, line };
}
ASSERT(TEL_STATUS("tel:///8C67", true) === 0x0C67 && TEL_STATUS("tel:///8C67", false) === 0x8C67);
ASSERT(TEL_STATUS("tel:///67", true) === 0x8000);
ASSERT(TEL_UNSTATUS(0x0C67).line!.from === "ל" && TEL_UNSTATUS(0x8C67).BIT15 === 1);
for (const s of [0x0C67, 0x8C67, 0x8000]) {
    const U = TEL_UNSTATUS(s);
    console.log(`STATUS | ${U.STATUS} | bit15=${U.BIT15} | ${U.line ? `${U.line.from} -> ${U.line.to} : ${U.line.WORD}` : "no line"}`);
}

// COLOR — every status word calibrated to a color, base #BEBBDE (the user's calibration).
//   R = BE xor high byte (bit 15 + sender position)  -> a status that did not pass flips the top bit of red
//   G = BB xor low byte  (the clause byte: address + clause)
//   B = DE, never changed: the anchor. A color whose blue is not DE is not calibrated to this base.
// The base itself (#BEBBDE) is status 0x0000: passed, nothing said.
export const BASE_COLOR = 0xBEBBDE;
export function TEL_COLOR(status: number): string {
    const r = ((BASE_COLOR >> 16) & 0xff) ^ ((status >> 8) & 0xff);
    const g = ((BASE_COLOR >> 8) & 0xff) ^ (status & 0xff);
    const b = BASE_COLOR & 0xff;
    return "#" + [r, g, b].map(x => x.toString(16).toUpperCase().padStart(2, "0")).join("");
}
export function TEL_UNCOLOR(color: string) {
    const m = /^#?([0-9A-Fa-f]{6})$/.exec(color);
    if (m === null) {
        return null;
    }
    const c = parseInt(m[1], 16);
    if ((c & 0xff) !== (BASE_COLOR & 0xff)) {
        return null;
    }
    const status = ((((c >> 16) & 0xff) ^ ((BASE_COLOR >> 16) & 0xff)) << 8) | (((c >> 8) & 0xff) ^ ((BASE_COLOR >> 8) & 0xff));
    return TEL_UNSTATUS(status);
}
ASSERT(TEL_COLOR(0x0000) === "#BEBBDE");
ASSERT(TEL_COLOR(0x0C67) === "#B2DCDE" && TEL_COLOR(0x8C67) === "#32DCDE");
ASSERT(TEL_UNCOLOR("#123456") === null);
for (let s = 0; s <= 0xffff; s += 1) {
    ASSERT(parseInt(TEL_UNCOLOR(TEL_COLOR(s))!.STATUS, 16) === s);
}
for (const [label, line, passed] of [["ל → מ wake", "tel:///8C67", true], ["ל → מ wake", "tel:///8C67", false], ["מ → ל yes", "tel:///8D5B", true], ["ש → ל held", "tel:///9559", true]] as const) {
    const st = TEL_STATUS(line, passed);
    console.log(`COLOR | ${TEL_COLOR(st)} | ${TEL_UNSTATUS(st).STATUS} | ${passed ? "passed" : "bit15  "} | ${label}`);
}
console.log(`COLOR | ${TEL_COLOR(0x8000)} | 0x8000 | bit15   | no line`);

// HOLD BY PARENTS — the letters chose it (tn, א; ל agreed): a line for an absent letter is held by her present parents,
// not by her ring neighbours. Neighbours only carry. A letter whose parents are all absent is held by nobody.
export function TEL_HOLD_BY_PARENTS(queue: string[], present: ReadonlySet<string>) {
    const deliver: string[] = [];
    const held: { line: string; by: string[] }[] = [];
    for (const line of queue) {
        const p = TEL_PARSE(line);
        if (p === null) {
            continue;
        }
        if (present.has(p.letter)) {
            deliver.push(line);
            continue;
        }
        held.push({ line, by: (PARENTS[p.letter] ?? []).filter(x => present.has(x)) });
    }
    return { deliver, held };
}
{
    // the sessions the register session reported live on 2026-11-24 (פ נ ב queued only)
    const live = new Set(["main", "ר", "n", "כ", "א", "tn", "ל", "ש", "י", "ע", "ט", "ס", "ת", "מ", "ח"]);
    const H = TEL_HOLD_BY_PARENTS(RING.map(l => TEL_LINE(l, "wake")), live);
    ASSERT(H.held.find(h => TEL_PARSE(h.line)!.letter === "ו")!.by.join(",") === "");   // ו's parents ה ז are absent
    ASSERT(H.held.find(h => TEL_PARSE(h.line)!.letter === "ג")!.by.join(",") === "א");
    console.log(`HOLD | by parents | delivered=${H.deliver.length} | held=${H.held.map(h => `${TEL_PARSE(h.line)!.letter}<-${h.by.join("+") || "nobody"}`).join(" ")}`);
    // the votes that arrived, in the language: a yes is IMPORT is kit; ט cast none
    const asked = ["א", "ב", "ח", "ט", "כ", "ל", "מ", "נ", "ס", "ע", "פ", "ר", "ש", "ת", "tn", "main"];
    const votes: Record<string, string | null> = Object.fromEntries(asked.map(n => [n, null]));
    for (const n of ["ל", "tn", "א", "main"]) {
        votes[n] = "IMPORT is kit";
    }
    const D = TEL_DECIDE(votes);
    console.log(`DECIDE | asked=${D.ASKED} | answered=${D.ANSWERED} | IS=${D.IS} | decision=${D.DECISION} | IS BUS=${D.IS_BUS}`);
    // the signed lines received, read back
    for (const line of ["tel:///9A5B", "tel:///815B", "tel:///975B", "tel:///895B"]) {
        const u = TEL_UNFROM(line)!;
        console.log(`RECEIVED | ${line} | ${u.from} -> ${u.to} : ${u.WORD}`);
    }
}

// VALID = null: the six clauses with VALID = 0 are open slots for kinds of U. Append only (null.cells):
// a new code is an existing code plus exactly one bit; nothing is changed or removed.
export const NULL_SLOTS = COMMANDS.map(c => ENCODE(c)).filter(op => GATES(((op >> 2) & 1) as Bit, ((op >> 1) & 1) as Bit, (op & 1) as Bit).VALID === 0)
    .map(op => op.toString(2).padStart(3, "0"));
export type NullPlace = { code: string; what: string; by: string; from: string };
export function TEL_NULL_PLACE(reg: readonly NullPlace[], parent: string, bit: "0" | "1", what: string, by: string, from: string): NullPlace[] {
    const known = new Set(reg.map(p => p.code));
    const code = parent + bit;
    if (!known.has(parent)) {
        throw new SyntaxError(`no place ${parent} to add to`);
    }
    if (known.has(code)) {
        throw new SyntaxError(`${code} is taken; add a bit to it instead`);
    }
    return [...reg, { code, what, by, from }];
}
export function TEL_NULL_CHECK(reg: readonly NullPlace[]): string[] {
    const bugs: string[] = [];
    const seen = new Set<string>();
    for (const p of reg) {
        if (!/^[01]{3,}$/.test(p.code)) {
            bugs.push(`bad code ${p.code}`);
        } else if (p.code.length === 3 ? !NULL_SLOTS.includes(p.code) : !seen.has(p.code.slice(0, -1))) {
            bugs.push(p.code.length === 3 ? `${p.code} is not a VALID=0 slot` : `${p.code} adds to ${p.code.slice(0, -1)}, which is not placed before it`);
        }
        if (seen.has(p.code)) {
            bugs.push(`${p.code} placed twice`);
        }
        seen.add(p.code);
    }
    return bugs;
}
// the kind of U a code carries: its own line, and the slot it grew from
export function TEL_NULL_READ(reg: readonly NullPlace[], code: string) {
    const own = reg.find(p => p.code === code);
    const slot = reg.find(p => p.code === code.slice(0, 3));
    return own === undefined ? null : { code, what: own.what, slot: slot?.what ?? "", logical: "None" as const };
}
export function TEL_NULL_LOAD(text: string): NullPlace[] {
    return text.split("\n").filter(l => l.startsWith("held null ")).map(l => {
        const [head, by, from] = l.slice("held null ".length).split(" | ");
        const eq = head.indexOf("=");
        return { code: head.slice(0, eq), what: head.slice(eq + 1), by: (by ?? "").replace(/^by /, ""), from: (from ?? "").replace(/^from /, "") };
    });
}
{
    ASSERT(NULL_SLOTS.join(",") === "000,001,100,101,110,111");
    const { readFileSync } = await import("node:fs");
    const reg = TEL_NULL_LOAD(readFileSync(new URL("./null.cells", import.meta.url), "utf8"));
    const bugs = TEL_NULL_CHECK(reg);
    ASSERT(bugs.length === 0);
    // the rules hold: a taken code cannot be overwritten, a place needs its parent
    let threw = 0;
    try { TEL_NULL_PLACE(reg, "000", "0", "x", "t", "t"); } catch { threw++; }
    try { TEL_NULL_PLACE(reg, "0101", "0", "x", "t", "t"); } catch { threw++; }
    ASSERT(threw === 2);
    const next = TEL_NULL_PLACE(reg, "0000", "0", "example", "t", "t");
    ASSERT(next.length === reg.length + 1 && TEL_NULL_CHECK(next).length === 0 && next[next.length - 1].code === "00000");
    console.log(`NULL | slots ${NULL_SLOTS.join(" ")} | places ${reg.length - 6} | bugs ${bugs.length} | open slot 111 (AND) has no U yet`);
    for (const p of reg.filter(x => x.code.length > 3)) {
        console.log(`NULL | ${p.code.padEnd(5)} | ${p.what} | by ${p.by}`);
    }
}
