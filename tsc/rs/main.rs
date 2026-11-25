fn main() {
    self_test();
}

// ============================================================
// RETURN / SELF-TEST
// ============================================================

fn self_test() {
    let src = "CHNK|ג|ב|ping".as_bytes();

    let frame = frame(3, Truth2::T, src).unwrap();
    let wire = transmit(&frame, Indent::I4);
    let received = receive(&wire, Indent::I4);

    assert_eq!(received.status, Tfu::T);
    assert_eq!(
        received.frame.as_ref().unwrap().body.as_deref(),
        Some(src)
    );

    println!("RETURN={:?}", received.status);
    println!("FRAME={}", hex_bytes(&frame));
    println!("WIRE_BYTES={}", wire.len());
    println!("BASE15={}", encode15(wire.len() as u128));
    println!("BASE85={}", encode85(wire.len() as u128));

    // HISTORY

    let mut history = HistoryRegister::default();

    let index = history.append(
        "BLOB",
        "local/self-test",
        &wire,
    );

    assert_eq!(history.get(index).unwrap().raw, wire);

    // TOGGLE / RESIDUAL

    let mut events = EventRegister::default();

    let first = events.apply(
        "TOGGLE/001",
        State::Zero,
        ToggleOperation::Flip,
        true,
    );

    let repeated = events.apply(
        "TOGGLE/001",
        State::One,
        ToggleOperation::Flip,
        true,
    );

    assert_eq!(first, repeated);

    // EXIT / STATUS[15]

    for k in [Bit::Zero, Bit::One] {
        let result = exit(k, 0x1234, 255);

        assert_eq!(result.exit_after, k.flip());
        assert_eq!(msb16(result.status), k);
        assert_eq!(result.status & 0x7FFF, 0x1234);

        println!("{:?}", result);
    }

    for n in 0..=256 {
        assert_eq!(exit_code(n), (n % 256) as u8);
    }

    // BASE85 / BASE15

    assert_eq!(BASE85.len(), 85);
    assert_eq!(BASE15.len(), 15);

    for n in 0..=65535u128 {
        assert_eq!(decode85(&encode85(n)), Some(n));
        assert_eq!(decode15(&encode15(n)), Some(n));
    }

    // TRANSMISSION REGISTER

    for row in MATRIX.iter().rev() {
        let code = encode(row.encoding);

        assert_eq!(code, row.code);
        assert_eq!(decode(code), Some(row.encoding));

        println!(
            "CODE={:02X} BIN={:04b} {:?}",
            code,
            code,
            row.encoding
        );
    }

    for code in RESERVED.iter().rev() {
        assert_eq!(decode(*code), None);
    }

    // BYTE DOMAIN: FF -> 00

    for indent in [
        Indent::I8,
        Indent::I4,
        Indent::I2,
    ] {
        for n in (0..=255u16).rev() {
            let line = byte_to_line(n as u8, indent);

            assert_eq!(
                line_to_byte(
                    &line[..line.len() - 1],
                    indent
                ),
                Some(n as u8)
            );
        }
    }

    // FRAME STATUS: U / F / T

    let short = transmit(
        &frame[..frame.len() - 3],
        Indent::I4,
    );

    assert_eq!(
        receive(&short, Indent::I4).status,
        Tfu::U
    );

    let mut wrong = frame.clone();
    wrong[6] ^= 1;

    assert_eq!(
        receive(
            &transmit(&wrong, Indent::I4),
            Indent::I4
        ).status,
        Tfu::F
    );

    let mut torn = wire.clone();
    torn[0] = 0xFF;

    assert_eq!(
        receive(&torn, Indent::I4).status,
        Tfu::U
    );

    // TRUTH2

    assert_eq!(not2(Truth2::T), Truth2::F);
    assert_eq!(not2(Truth2::F), Truth2::T);
    assert_eq!(not2(Truth2::U), Truth2::U);
    assert_eq!(not2(Truth2::R), Truth2::R);

    println!("SELECT=T");
    println!("EXIT_CODE_256={}", exit_code(256));
    println!("GIT_PUSH=NOT_EXECUTED");
    println!("STATUS=T");
}

// ============================================================
// DISPLAY / RAW GEOMETRY
// ============================================================

pub fn show(stream: &[u8]) -> String {
    let mut out = String::new();

    for byte in stream {
        match *byte {
            TAB => out.push('→'),
            SPACE => out.push('·'),
            LF => out.push_str("↵\n"),
            _ => out.push('?'),
        }
    }

    out
}

pub fn hex_bytes(src: &[u8]) -> String {
    src.iter()
        .map(|b| format!("{:02X}", b))
        .collect::<Vec<_>>()
        .join(" ")
}

pub fn bin(byte: u8) -> String {
    format!("{:08b}", byte)
}

pub fn bin4(code: u8) -> String {
    format!("{:04b}", code)
}

pub fn hex(byte: u8) -> String {
    format!("{:02X}", byte)
}

pub fn raw(src: &[u8]) -> Vec<u8> {
    src.to_vec()
}

// ============================================================
// 2B — RETURN
// ============================================================

#[derive(Debug, Clone)]
pub struct Return<T> {
    pub status: Tfu,
    pub value: Option<T>,
    pub refs: Vec<String>,
    pub residual: Vec<Vec<u8>>,
    pub blocker: Option<String>,
}

impl<T> Return<T> {
    pub fn completed(
        value: T,
        refs: Vec<String>,
    ) -> Self {
        Self {
            status: Tfu::T,
            value: Some(value),
            refs,
            residual: Vec::new(),
            blocker: None,
        }
    }

    pub fn held(
        value: Option<T>,
        refs: Vec<String>,
        residual: Vec<Vec<u8>>,
        blocker: impl Into<String>,
    ) -> Self {
        Self {
            status: Tfu::U,
            value,
            refs,
            residual,
            blocker: Some(blocker.into()),
        }
    }

    pub fn failed(
        value: Option<T>,
        refs: Vec<String>,
        residual: Vec<Vec<u8>>,
        blocker: impl Into<String>,
    ) -> Self {
        Self {
            status: Tfu::F,
            value,
            refs,
            residual,
            blocker: Some(blocker.into()),
        }
    }
}

// ============================================================
// 2A — HISTORY
// ============================================================

#[derive(Debug, Clone)]
pub struct HistoryRecord {
    pub sequence: u64,
    pub kind: String,
    pub reference: String,
    pub raw: Vec<u8>,
    pub timestamp: u64,
}

#[derive(Debug, Default)]
pub struct HistoryRegister {
    records: Vec<HistoryRecord>,
}

impl HistoryRegister {
    pub fn query<F>(
        &self,
        predicate: F,
    ) -> Vec<HistoryRecord>
    where
        F: Fn(&HistoryRecord) -> bool,
    {
        self.records
            .iter()
            .filter(|record| predicate(record))
            .cloned()
            .collect()
    }

    pub fn get(
        &self,
        index: usize,
    ) -> Option<HistoryRecord> {
        self.records.get(index).cloned()
    }

    pub fn append(
        &mut self,
        kind: &str,
        reference: &str,
        raw: &[u8],
    ) -> usize {
        let index = self.records.len();

        self.records.push(HistoryRecord {
            sequence: index as u64,
            kind: kind.to_owned(),
            reference: reference.to_owned(),
            raw: raw.to_vec(),
            timestamp: now(),
        });

        index
    }

    pub fn return_all(&self) -> Vec<HistoryRecord> {
        self.records.clone()
    }
}

// ============================================================
// 29 — FAN-IN / FAN-OUT
// ============================================================

#[derive(Debug, Clone)]
pub struct Response<T> {
    pub query_id: String,
    pub origin: String,
    pub sequence: u64,
    pub value: T,
    pub status: Tfu,
    pub reference: String,
}

pub fn fan_in<T: Clone>(
    query_id: &str,
    responses: &[Response<T>],
) -> Vec<Response<T>> {
    responses
        .iter()
        .filter(|response| {
            response.query_id == query_id
        })
        .cloned()
        .collect()
}

#[derive(Debug, Clone)]
pub struct Dispatch<T> {
    pub target: String,
    pub sequence: usize,
    pub src: T,
}

pub fn fan_out<T: Clone>(
    src: &T,
    targets: &[String],
) -> Vec<Dispatch<T>> {
    targets
        .iter()
        .enumerate()
        .map(|(sequence, target)| Dispatch {
            target: target.clone(),
            sequence,
            src: src.clone(),
        })
        .collect()
}

// ============================================================
// 28 — TRANSMISSION TOGGLES
// ============================================================

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum EncodingOperation {
    ToggleMode,
    ToggleWrap,
    NextIndent,
    PreviousIndent,
    SetIndent2,
    SetIndent4,
    SetIndent8,
    Hold,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct EncodingTransition {
    pub status: Tfu,
    pub operation: EncodingOperation,
    pub state_before: Encoding,
    pub state_after: Encoding,
    pub residual: Encoding,
    pub code: u8,
    pub raw: Vec<u8>,
}

pub fn toggle_encoding(
    state: Encoding,
    operation: EncodingOperation,
    authorized: bool,
) -> EncodingTransition {
    let mut next = state;

    if authorized {
        match operation {
            EncodingOperation::ToggleMode => {
                next.mode = match state.mode {
                    Mode::Space => Mode::Tab,
                    Mode::Tab => Mode::Space,
                };
            }

            EncodingOperation::ToggleWrap => {
                next.wrap = match state.wrap {
                    Wrap::NoWrap => Wrap::SoftWrap,
                    Wrap::SoftWrap => Wrap::NoWrap,
                };
            }

            EncodingOperation::NextIndent => {
                next.indent = match state.indent {
                    Indent::I2 => Indent::I4,
                    Indent::I4 => Indent::I8,
                    Indent::I8 => Indent::I2,
                };
            }

            EncodingOperation::PreviousIndent => {
                next.indent = match state.indent {
                    Indent::I2 => Indent::I8,
                    Indent::I4 => Indent::I2,
                    Indent::I8 => Indent::I4,
                };
            }

            EncodingOperation::SetIndent2 => {
                next.indent = Indent::I2;
            }

            EncodingOperation::SetIndent4 => {
                next.indent = Indent::I4;
            }

            EncodingOperation::SetIndent8 => {
                next.indent = Indent::I8;
            }

            EncodingOperation::Hold => {}
        }
    }

    EncodingTransition {
        status: if authorized {
            Tfu::T
        } else {
            Tfu::U
        },
        operation,
        state_before: state,
        state_after: next,
        residual: state,
        code: encode(next),
        raw: raw_indent(next),
    }
}

// ============================================================
// 27 — DECODE / ENCODE
// ============================================================

pub fn decode(code: u8) -> Option<Encoding> {
    if code > 0x0B {
        return None;
    }

    let indent = match (code >> 2) & 0b11 {
        0b00 => Indent::I2,
        0b01 => Indent::I4,
        0b10 => Indent::I8,
        _ => return None,
    };

    let mode = if code & 0b10 != 0 {
        Mode::Tab
    } else {
        Mode::Space
    };

    let wrap = if code & 0b01 != 0 {
        Wrap::SoftWrap
    } else {
        Wrap::NoWrap
    };

    Some(Encoding {
        indent,
        mode,
        wrap,
    })
}

pub fn encode(input: Encoding) -> u8 {
    let i = match input.indent {
        Indent::I2 => 0b00,
        Indent::I4 => 0b01,
        Indent::I8 => 0b10,
    };

    let m = match input.mode {
        Mode::Space => 0,
        Mode::Tab => 1,
    };

    let w = match input.wrap {
        Wrap::NoWrap => 0,
        Wrap::SoftWrap => 1,
    };

    (i << 2) | (m << 1) | w
}

// ============================================================
// 26 — TRANSMISSION FRAME
// ============================================================

#[derive(Debug, Clone)]
pub struct Transmission {
    pub transmission_id: String,
    pub query_id: String,
    pub signal_id: String,
    pub toggle_id: String,
    pub origin: String,
    pub target: Vec<String>,
    pub src_ref: String,
    pub blob_id: String,
    pub note_ref: String,
    pub encoding: Encoding,
    pub code: u8,
    pub byte_length: usize,
    pub sequence: u64,
    pub ttl: u64,
    pub return_ref: String,
}

#[derive(Debug, Clone)]
pub struct WireFrame {
    pub encoding: Encoding,
    pub code: u8,
    pub header: Header,
    pub frame: Vec<u8>,
    pub wire: Vec<u8>,
    pub byte_length: usize,
}

pub fn decode_transmission(
    input: &WireFrame,
) -> Received {
    if encode(input.encoding) != input.code
        || input.wire.len() != input.byte_length
    {
        return Received {
            status: Tfu::U,
            bytes: Vec::new(),
            frame: None,
            residual: input.wire.clone(),
        };
    }

    receive(
        &input.wire,
        input.encoding.indent,
    )
}

pub fn encode_transmission(
    id6: u8,
    truth: Truth2,
    body: &[u8],
    encoding: Encoding,
) -> Result<WireFrame, String> {
    let framed = frame(id6, truth, body)?;

    let wire = transmit(
        &framed,
        encoding.indent,
    );

    Ok(WireFrame {
        encoding,
        code: encode(encoding),
        header: read_head(framed[0]),
        frame: framed,
        byte_length: wire.len(),
        wire,
    })
}

// ============================================================
// 25 — WRAP
//
// WRAP is metadata.
// NoWrap and SoftWrap do not alter SRC bytes.
// ============================================================

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Wrap {
    NoWrap,
    SoftWrap,
}

// ============================================================
// 24 — TRANSMISSION MATRIX
//
// REVERSE: 0B -> 00
// ============================================================

#[derive(Debug, Clone, Copy)]
pub struct MatrixRow {
    pub code: u8,
    pub encoding: Encoding,
}

const fn row(
    code: u8,
    indent: Indent,
    mode: Mode,
    wrap: Wrap,
) -> MatrixRow {
    MatrixRow {
        code,
        encoding: Encoding {
            indent,
            mode,
            wrap,
        },
    }
}

pub const MATRIX: [MatrixRow; 12] = [
    row(0x00, Indent::I2, Mode::Space, Wrap::NoWrap),
    row(0x01, Indent::I2, Mode::Space, Wrap::SoftWrap),
    row(0x02, Indent::I2, Mode::Tab, Wrap::NoWrap),
    row(0x03, Indent::I2, Mode::Tab, Wrap::SoftWrap),

    row(0x04, Indent::I4, Mode::Space, Wrap::NoWrap),
    row(0x05, Indent::I4, Mode::Space, Wrap::SoftWrap),
    row(0x06, Indent::I4, Mode::Tab, Wrap::NoWrap),
    row(0x07, Indent::I4, Mode::Tab, Wrap::SoftWrap),

    row(0x08, Indent::I8, Mode::Space, Wrap::NoWrap),
    row(0x09, Indent::I8, Mode::Space, Wrap::SoftWrap),
    row(0x0A, Indent::I8, Mode::Tab, Wrap::NoWrap),
    row(0x0B, Indent::I8, Mode::Tab, Wrap::SoftWrap),
];

pub const RESERVED: [u8; 4] = [
    0x0C,
    0x0D,
    0x0E,
    0x0F,
];

// ============================================================
// 23–22 — ENCODING REGISTER
//
// I1 I0 M W
//
// 12 active states.
// 4 reserved states.
// ============================================================

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Encoding {
    pub indent: Indent,
    pub mode: Mode,
    pub wrap: Wrap,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Mode {
    Space,
    Tab,
}

// ============================================================
// 21–20 — TOGGLE HISTORY / EVENT REGISTER
// ============================================================

#[derive(Debug, Default)]
pub struct EventRegister {
    processed: HashMap<String, Transition>,
}

impl EventRegister {
    pub fn apply(
        &mut self,
        id: &str,
        state: State,
        operation: ToggleOperation,
        authorized: bool,
    ) -> Transition {
        if let Some(previous) = self.processed.get(id) {
            return previous.clone();
        }

        let result = transition(
            state,
            operation,
            authorized,
        );

        if result.status == Tfu::T {
            self.processed.insert(
                id.to_owned(),
                result.clone(),
            );
        }

        result
    }
}

// ============================================================
// 1F–1E — TOGGLE TRANSPORT / FRAME
// ============================================================

#[derive(Debug, Clone)]
pub struct Toggle {
    pub toggle_id: String,
    pub query_id: String,
    pub signal_id: String,
    pub origin: String,
    pub target: String,
    pub station: String,
    pub state_before: State,
    pub operation: ToggleOperation,
    pub select: State,
    pub state_after: State,
    pub residual: State,
    pub src_ref: String,
    pub return_ref: String,
    pub ttl: u64,
}

// ============================================================
// 1D–1C — TOGGLE OPERATIONS
// ============================================================

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ToggleOperation {
    Return,
    Hold,
    Flip,
    Set1,
    Set0,
    Get,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Transition {
    pub status: Tfu,
    pub operation: ToggleOperation,
    pub state_before: State,
    pub state_after: State,
    pub residual: State,
}

pub fn transition(
    state: State,
    operation: ToggleOperation,
    authorized: bool,
) -> Transition {
    let next = if !authorized {
        state
    } else {
        match operation {
            ToggleOperation::Return
            | ToggleOperation::Hold
            | ToggleOperation::Get => state,

            ToggleOperation::Flip => not(state),

            ToggleOperation::Set1 => State::One,

            ToggleOperation::Set0 => State::Zero,
        }
    };

    Transition {
        status: if !authorized || next == State::U {
            Tfu::U
        } else {
            Tfu::T
        },
        operation,
        state_before: state,
        state_after: next,
        residual: state,
    }
}

pub fn not(state: State) -> State {
    match state {
        State::Zero => State::One,
        State::One => State::Zero,
        State::U => State::U,
    }
}

// ============================================================
// EXIT / STATUS BIT 15
// ============================================================

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct ExitResult {
    pub exit_code: u8,
    pub exit_before: Bit,
    pub exit_after: Bit,
    pub status: u16,
    pub status_bit_15: Bit,
    pub residual: Bit,
}

pub fn exit(
    k: Bit,
    status: u16,
    code: i64,
) -> ExitResult {
    ExitResult {
        exit_code: exit_code(code),
        exit_before: k,
        exit_after: k.flip(),
        status: (status & 0x7FFF)
            | ((k as u16) << 15),
        status_bit_15: k,
        residual: k,
    }
}

pub fn msb16(value: u16) -> Bit {
    Bit::from_bool(value & 0x8000 != 0)
}

pub fn msb8(value: u8) -> Bit {
    Bit::from_bool(value & 0x80 != 0)
}

pub fn lsb(value: u64) -> Bit {
    Bit::from_bool(value & 1 != 0)
}

pub fn exit_code(code: i64) -> u8 {
    code.rem_euclid(256) as u8
}

// ============================================================
// BASE85 / BASE15
//
// Numeric radix.
// Not Base64.
// ============================================================

pub fn decode85(src: &str) -> Option<u128> {
    unradix(src, BASE85)
}

pub fn decode15(src: &str) -> Option<u128> {
    unradix(src, BASE15)
}

pub fn encode85(value: u128) -> String {
    radix(value, BASE85)
}

pub fn encode15(value: u128) -> String {
    radix(value, BASE15)
}

pub fn unradix(
    src: &str,
    alphabet: &str,
) -> Option<u128> {
    if src.is_empty() || alphabet.len() < 2 {
        return None;
    }

    let base = alphabet.len() as u128;
    let mut value = 0u128;

    for byte in src.bytes() {
        let digit = alphabet
            .bytes()
            .position(|b| b == byte)?
            as u128;

        value = value
            .checked_mul(base)?
            .checked_add(digit)?;
    }

    Some(value)
}

pub fn radix(
    mut value: u128,
    alphabet: &str,
) -> String {
    assert!(alphabet.len() >= 2);
    assert!(alphabet.is_ascii());

    let base = alphabet.len() as u128;
    let digits = alphabet.as_bytes();

    let mut out = Vec::new();

    loop {
        let remainder = (value % base) as usize;

        out.push(digits[remainder]);

        value /= base;

        if value == 0 {
            break;
        }
    }

    out.reverse();

    String::from_utf8(out).unwrap()
}

// ============================================================
// TX_BITS — RECEIVE
// ============================================================

#[derive(Debug, Clone)]
pub struct Received {
    pub status: Tfu,
    pub bytes: Vec<ReadByte>,
    pub frame: Option<Unframed>,
    pub residual: Vec<u8>,
}

#[derive(Debug, Clone)]
pub struct ReadByte {
    pub status: Tfu,
    pub value: Option<u8>,
    pub raw: Vec<u8>,
}

pub fn receive(
    stream: &[u8],
    indent: Indent,
) -> Received {
    let mut decoded = Vec::new();
    let mut start = 0usize;

    for (i, byte) in stream.iter().enumerate() {
        if *byte != LF {
            continue;
        }

        let line = &stream[start..i];

        let value = line_to_byte(
            line,
            indent,
        );

        decoded.push(ReadByte {
            status: if value.is_some() {
                Tfu::T
            } else {
                Tfu::U
            },
            value,
            raw: line.to_vec(),
        });

        start = i + 1;
    }

    if start < stream.len() {
        decoded.push(ReadByte {
            status: Tfu::U,
            value: None,
            raw: stream[start..].to_vec(),
        });
    }

    if decoded.iter().any(|b| b.value.is_none()) {
        return Received {
            status: Tfu::U,
            bytes: decoded,
            frame: None,
            residual: stream.to_vec(),
        };
    }

    let bytes: Vec<u8> = decoded
        .iter()
        .map(|b| b.value.unwrap())
        .collect();

    let frame = unframe(&bytes);
    let status = frame.status;

    Received {
        status,
        bytes: decoded,
        frame: Some(frame),
        residual: if status == Tfu::T {
            Vec::new()
        } else {
            stream.to_vec()
        },
    }
}

// ============================================================
// TX_BITS — LINE TO BYTE
// ============================================================

pub fn line_to_byte(
    line: &[u8],
    indent: Indent,
) -> Option<u8> {
    let width = indent as usize;

    let mut count = 0usize;
    let mut value = 0u8;
    let mut i = 0usize;

    while i < line.len() {
        match line[i] {
            TAB => {
                if count >= 8 {
                    return None;
                }

                value = (value << 1) | 1;

                count += 1;
                i += 1;
            }

            SPACE => {
                let start = i;

                while i < line.len()
                    && line[i] == SPACE
                {
                    i += 1;
                }

                let run = i - start;

                if run % width != 0 {
                    return None;
                }

                let zeros = run / width;

                if count + zeros > 8 {
                    return None;
                }

                for _ in 0..zeros {
                    value <<= 1;
                    count += 1;
                }
            }

            _ => return None,
        }
    }

    if count == 8 {
        Some(value)
    } else {
        None
    }
}

// ============================================================
// TX_BITS — TRANSMIT
// ============================================================

pub fn transmit(
    bytes: &[u8],
    indent: Indent,
) -> Vec<u8> {
    let mut out = Vec::new();

    for byte in bytes {
        out.extend(
            byte_to_line(*byte, indent)
        );
    }

    out
}

pub fn byte_to_line(
    byte: u8,
    indent: Indent,
) -> Vec<u8> {
    let mut line = Vec::with_capacity(
        8 * indent as usize + 1
    );

    for i in (0..8).rev() {
        let bit = Bit::from_bool(
            ((byte >> i) & 1) != 0
        );

        line.extend(
            raw_signal(bit, indent)
        );
    }

    line.push(LF);

    line
}

// ============================================================
// TX_BITS — UNFRAME
// ============================================================

#[derive(Debug, Clone)]
pub struct Unframed {
    pub status: Tfu,
    pub id6: Option<u8>,
    pub truth: Truth2,
    pub reserved: bool,
    pub body: Option<Vec<u8>>,
    pub why: String,
    pub residual: Vec<u8>,
}

pub fn unframe(bytes: &[u8]) -> Unframed {
    let mut out = Unframed {
        status: Tfu::U,
        id6: None,
        truth: Truth2::U,
        reserved: false,
        body: None,
        why: String::new(),
        residual: bytes.to_vec(),
    };

    if bytes.len() < 6 {
        out.why =
            "shorter than HEAD+LEN+CHK".into();

        return out;
    }

    let len = u32::from_be_bytes(
        bytes[1..5].try_into().unwrap()
    ) as usize;

    if len.checked_add(6) != Some(bytes.len()) {
        out.why = format!(
            "LEN says {}, {} body bytes came",
            len,
            bytes.len() - 6
        );

        return out;
    }

    let header = read_head(bytes[0]);

    out.id6 = Some(header.id6);
    out.truth = header.truth;
    out.reserved = header.reserved;

    let expected = xor(
        &bytes[..bytes.len() - 1]
    );

    let actual = bytes[bytes.len() - 1];

    if expected != actual {
        out.status = Tfu::F;

        out.why = format!(
            "CHK {:02X} != {:02X}",
            expected,
            actual
        );

        return out;
    }

    out.status = Tfu::T;
    out.body = Some(bytes[5..5 + len].to_vec());
    out.residual.clear();

    out
}

// ============================================================
// TX_BITS — FRAME
//
// [HEAD][LEN BE32][BODY][CHK]
// ============================================================

pub fn frame(
    id6: u8,
    truth: Truth2,
    body: &[u8],
) -> Result<Vec<u8>, String> {
    let len = u32::try_from(body.len())
        .map_err(|_| "LEN".to_owned())?;

    let capacity = body.len()
        .checked_add(6)
        .ok_or_else(|| "FRAME_LENGTH".to_owned())?;

    let mut out = Vec::with_capacity(capacity);

    out.push(head(id6, truth)?);

    out.extend_from_slice(
        &len.to_be_bytes()
    );

    out.extend_from_slice(body);

    let chk = xor(&out);

    out.push(chk);

    Ok(out)
}

pub fn xor(bytes: &[u8]) -> u8 {
    bytes.iter()
        .fold(0u8, |acc, b| acc ^ *b)
}

// ============================================================
// TX_BITS — HEAD / TRUTH2
// ============================================================

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Header {
    pub id6: u8,
    pub truth: Truth2,
    pub reserved: bool,
}

pub fn read_head(head: u8) -> Header {
    let id6 = head >> 2;

    Header {
        id6,
        truth: Truth2::from_bits(head & 0b11),
        reserved: id6 >= 0x3E,
    }
}

pub fn head(
    id6: u8,
    truth: Truth2,
) -> Result<u8, String> {
    if id6 > 63 {
        return Err("ID6".into());
    }

    Ok((id6 << 2) | truth as u8)
}

pub fn not2(truth: Truth2) -> Truth2 {
    match truth {
        Truth2::T => Truth2::F,
        Truth2::F => Truth2::T,
        Truth2::U => Truth2::U,
        Truth2::R => Truth2::R,
    }
}

// ============================================================
// 1B–1A — WHITESPACE
// ============================================================

pub fn column(
    raw: &[u8],
    width: Indent,
    start: usize,
) -> usize {
    let width = width as usize;
    let mut column = start;

    for byte in raw {
        match *byte {
            TAB => {
                column += width - column % width;
            }

            SPACE => {
                column += 1;
            }

            _ => break,
        }
    }

    column
}

// ============================================================
// 19 — SIGNAL FRAME
// ============================================================

#[derive(Debug, Clone)]
pub struct Signal {
    pub signal_id: String,
    pub query_id: String,
    pub origin: String,
    pub target: Vec<String>,
    pub src_ref: String,
    pub blob_id: String,
    pub note_ref: String,
    pub signal: State,
    pub position: Position,
    pub ttl: u64,
}

#[derive(Debug, Clone, Copy)]
pub struct Position {
    pub byte_offset: usize,
    pub char_offset: usize,
    pub column: usize,
    pub indent: Indent,
    pub tab_width: Indent,
}

// ============================================================
// 18–16 — RAW SIGNAL / INDENT
// ============================================================

pub fn read_signal(
    raw: &[u8],
    indent: Indent,
) -> State {
    if raw == [TAB] {
        return State::One;
    }

    if raw.len() == indent as usize
        && raw.iter().all(|b| *b == SPACE)
    {
        return State::Zero;
    }

    State::U
}

pub fn raw_indent(
    encoding: Encoding,
) -> Vec<u8> {
    raw_signal(
        match encoding.mode {
            Mode::Space => Bit::Zero,
            Mode::Tab => Bit::One,
        },
        encoding.indent,
    )
}

pub fn raw_signal(
    signal: Bit,
    indent: Indent,
) -> Vec<u8> {
    match signal {
        Bit::One => vec![TAB],

        Bit::Zero => vec![
            SPACE;
            indent as usize
        ],
    }
}

// ============================================================
// 15–10 — GIT BARE TRANSPORT
// ============================================================

#[derive(Debug, Clone)]
pub struct GitRef {
    pub reference: String,
    pub oid: String,
}

#[derive(Debug, Clone)]
pub struct GitBare {
    pub directory: PathBuf,
    pub remote: String,
    pub agent: String,
}

impl GitBare {
    pub fn receive_ref(
        &self,
        reference: &str,
        indent: Indent,
    ) -> Return<Received> {
        let refs = vec![reference.to_owned()];

        if let Err(error) = self.fetch_ref(reference) {
            return Return::held(
                None,
                refs,
                Vec::new(),
                error,
            );
        }

        let oid = match self.read_ref(reference) {
            Ok(oid) => oid,

            Err(error) => {
                return Return::held(
                    None,
                    refs,
                    Vec::new(),
                    error,
                );
            }
        };

        let raw = match self.read_blob(&oid) {
            Ok(raw) => raw,

            Err(error) => {
                return Return::held(
                    None,
                    refs,
                    Vec::new(),
                    error,
                );
            }
        };

        let result = receive(&raw, indent);

        match result.status {
            Tfu::T => {
                Return::completed(result, refs)
            }

            Tfu::F => {
                Return::failed(
                    Some(result),
                    refs,
                    vec![raw],
                    "FRAME_CHECKSUM",
                )
            }

            Tfu::U => {
                Return::held(
                    Some(result),
                    refs,
                    vec![raw],
                    "FRAME_HELD",
                )
            }
        }
    }

    pub fn broadcast(
        &self,
        sequence: u64,
        id6: u8,
        truth: Truth2,
        body: &[u8],
        encoding: Encoding,
        authorized: bool,
    ) -> Return<Transmission> {
        if !authorized {
            return Return::held(
                None,
                Vec::new(),
                vec![body.to_vec()],
                "NOT_AUTHORIZED",
            );
        }

        let wire = match encode_transmission(
            id6,
            truth,
            body,
            encoding,
        ) {
            Ok(wire) => wire,

            Err(error) => {
                return Return::held(
                    None,
                    Vec::new(),
                    vec![body.to_vec()],
                    error,
                );
            }
        };

        let payload = self.push(
            "signals",
            sequence,
            &wire.wire,
            authorized,
        );

        let transmission = Transmission {
            transmission_id: format!(
                "{}/{:020}",
                self.agent,
                sequence
            ),
            query_id: String::new(),
            signal_id: format!(
                "{}/{:020}",
                self.agent,
                sequence
            ),
            toggle_id: String::new(),
            origin: self.agent.clone(),
            target: Vec::new(),
            src_ref: String::new(),
            blob_id: payload.value
                .clone()
                .unwrap_or_default(),
            note_ref: format!(
                "{}{}",
                NOTE,
                self.agent
            ),
            encoding,
            code: wire.code,
            byte_length: wire.byte_length,
            sequence,
            ttl: 0,
            return_ref: String::new(),
        };

        if payload.status != Tfu::T {
            return Return::held(
                Some(transmission),
                payload.refs,
                payload.residual,
                payload.blocker.unwrap_or_else(
                    || "PAYLOAD_HELD".into()
                ),
            );
        }

        // Explicit metadata; WRAP cannot be inferred
        // from the whitespace payload.

        let metadata = format!(
            concat!(
                "TRANSMISSION_ID={}\n",
                "ORIGIN={}\n",
                "BLOB_ID={}\n",
                "INDENT={}\n",
                "MODE={}\n",
                "WRAP={}\n",
                "CODE={:02X}\n",
                "BYTE_LENGTH={}\n",
                "SEQUENCE={}\n"
            ),
            transmission.transmission_id,
            transmission.origin,
            transmission.blob_id,
            encoding.indent as u8,
            match encoding.mode {
                Mode::Space => "SPACE",
                Mode::Tab => "TAB",
            },
            match encoding.wrap {
                Wrap::NoWrap => "NO_WRAP",
                Wrap::SoftWrap => "SOFT_WRAP",
            },
            transmission.code,
            transmission.byte_length,
            sequence,
        );

        let meta = self.push(
            "transmissions",
            sequence,
            metadata.as_bytes(),
            authorized,
        );

        let mut refs = payload.refs;
        refs.extend(meta.refs);

        if meta.status != Tfu::T {
            return Return::held(
                Some(transmission),
                refs,
                meta.residual,
                meta.blocker.unwrap_or_else(
                    || "METADATA_HELD".into()
                ),
            );
        }

        Return::completed(
            transmission,
            refs,
        )
    }

    pub fn append_note(
        &self,
        oid: &str,
        raw: &[u8],
        authorized: bool,
    ) -> Return<String> {
        if !authorized
            || !valid_agent(&self.agent)
            || !valid_oid(oid)
        {
            return Return::held(
                None,
                Vec::new(),
                vec![raw.to_vec()],
                "NOTE_HELD",
            );
        }

        let reference = format!(
            "{}{}",
            NOTE,
            self.agent
        );

        let argument = format!(
            "--ref={}",
            reference
        );

        let result = self.git(
            Some(raw),
            &[
                "notes",
                &argument,
                "append",
                "-F",
                "-",
                oid,
            ],
        );

        if let Err(error) = result {
            return Return::held(
                Some(oid.to_owned()),
                vec![reference],
                vec![raw.to_vec()],
                error,
            );
        }

        if let Err(error) = self.push_ref(&reference) {
            return Return::held(
                Some(oid.to_owned()),
                vec![reference],
                vec![raw.to_vec()],
                error,
            );
        }

        Return::completed(
            oid.to_owned(),
            vec![reference],
        )
    }

    pub fn poll(
        &self,
        kind: &str,
    ) -> Result<Vec<GitRef>, String> {
        if !valid_kind(kind) {
            return Err("INVALID_KIND".into());
        }

        let pattern = format!(
            "refs/{}/*",
            kind
        );

        let out = self.git(
            None,
            &[
                "ls-remote",
                "--refs",
                "--",
                &self.remote,
                &pattern,
            ],
        )?;

        let text = String::from_utf8(out)
            .map_err(|e| e.to_string())?;

        let mut refs = Vec::new();

        for line in text.lines() {
            let fields: Vec<_> =
                line.split_whitespace().collect();

            if fields.len() != 2 {
                continue;
            }

            if !valid_oid(fields[0]) {
                continue;
            }

            refs.push(GitRef {
                oid: fields[0].to_owned(),
                reference: fields[1].to_owned(),
            });
        }

        Ok(refs)
    }

    pub fn fetch_ref(
        &self,
        reference: &str,
    ) -> Result<(), String> {
        self.check_ref(reference)?;

        let refspec = format!(
            "{}:{}",
            reference,
            reference
        );

        self.git(
            None,
            &[
                "fetch",
                "--no-tags",
                "--",
                &self.remote,
                &refspec,
            ],
        )?;

        Ok(())
    }

    pub fn push(
        &self,
        kind: &str,
        sequence: u64,
        raw: &[u8],
        authorized: bool,
    ) -> Return<String> {
        if !authorized {
            return Return::held(
                None,
                Vec::new(),
                vec![raw.to_vec()],
                "NOT_AUTHORIZED",
            );
        }

        let reference = match make_ref(
            kind,
            &self.agent,
            sequence,
        ) {
            Ok(reference) => reference,

            Err(error) => {
                return Return::held(
                    None,
                    Vec::new(),
                    vec![raw.to_vec()],
                    error,
                );
            }
        };

        let oid = match self.write_blob(raw) {
            Ok(oid) => oid,

            Err(error) => {
                return Return::held(
                    None,
                    vec![reference],
                    vec![raw.to_vec()],
                    error,
                );
            }
        };

        if let Err(error) =
            self.create_ref(&reference, &oid)
        {
            return Return::held(
                Some(oid),
                vec![reference],
                vec![raw.to_vec()],
                error,
            );
        }

        if let Err(error) =
            self.push_ref(&reference)
        {
            return Return::held(
                Some(oid),
                vec![reference],
                vec![raw.to_vec()],
                error,
            );
        }

        Return::completed(
            oid,
            vec![reference],
        )
    }

    pub fn push_ref(
        &self,
        reference: &str,
    ) -> Result<(), String> {
        self.check_ref(reference)?;

        if self.remote.is_empty() {
            return Err("REMOTE_UNAVAILABLE".into());
        }

        let refspec = format!(
            "{}:{}",
            reference,
            reference
        );

        self.git(
            None,
            &[
                "push",
                "--",
                &self.remote,
                &refspec,
            ],
        )?;

        Ok(())
    }

    pub fn create_ref(
        &self,
        reference: &str,
        oid: &str,
    ) -> Result<(), String> {
        self.check_ref(reference)?;

        if !valid_oid(oid) {
            return Err("INVALID_OID".into());
        }

        let zero = "0".repeat(oid.len());

        self.git(
            None,
            &[
                "update-ref",
                reference,
                oid,
                &zero,
            ],
        )?;

        Ok(())
    }

    pub fn read_ref(
        &self,
        reference: &str,
    ) -> Result<String, String> {
        self.check_ref(reference)?;

        let out = self.git(
            None,
            &[
                "show-ref",
                "--verify",
                "--hash",
                reference,
            ],
        )?;

        let oid = String::from_utf8(out)
            .map_err(|e| e.to_string())?
            .trim()
            .to_owned();

        if !valid_oid(&oid) {
            return Err("INVALID_OID".into());
        }

        Ok(oid)
    }

    pub fn read_blob(
        &self,
        oid: &str,
    ) -> Result<Vec<u8>, String> {
        if !valid_oid(oid) {
            return Err("INVALID_OID".into());
        }

        self.git(
            None,
            &[
                "cat-file",
                "blob",
                oid,
            ],
        )
    }

    pub fn write_blob(
        &self,
        raw: &[u8],
    ) -> Result<String, String> {
        let out = self.git(
            Some(raw),
            &[
                "hash-object",
                "-w",
                "--stdin",
            ],
        )?;

        let oid = String::from_utf8(out)
            .map_err(|e| e.to_string())?
            .trim()
            .to_owned();

        if !valid_oid(&oid) {
            return Err("INVALID_OID".into());
        }

        Ok(oid)
    }

    fn check_ref(
        &self,
        reference: &str,
    ) -> Result<(), String> {
        if !reference.starts_with("refs/") {
            return Err("INVALID_REF".into());
        }

        self.git(
            None,
            &[
                "check-ref-format",
                reference,
            ],
        )?;

        Ok(())
    }

    fn git(
        &self,
        input: Option<&[u8]>,
        args: &[&str],
    ) -> Result<Vec<u8>, String> {
        let mut command = Command::new("git");

        command
            .arg("--git-dir")
            .arg(&self.directory)
            .args(args)
            .stdout(Stdio::piped())
            .stderr(Stdio::piped());

        if input.is_some() {
            command.stdin(Stdio::piped());
        } else {
            command.stdin(Stdio::null());
        }

        let mut child = command
            .spawn()
            .map_err(|e| e.to_string())?;

        let writer = if let Some(raw) = input {
            let mut stdin = child.stdin
                .take()
                .ok_or_else(
                    || "STDIN_UNAVAILABLE".to_owned()
                )?;

            let raw = raw.to_vec();

            Some(std::thread::spawn(move || {
                stdin.write_all(&raw)
            }))
        } else {
            None
        };

        let output = child
            .wait_with_output()
            .map_err(|e| e.to_string())?;

        if let Some(writer) = writer {
            writer
                .join()
                .map_err(
                    |_| "STDIN_THREAD".to_owned()
                )?
                .map_err(|e| e.to_string())?;
        }

        if !output.status.success() {
            return Err(
                String::from_utf8_lossy(
                    &output.stderr
                ).into_owned()
            );
        }

        Ok(output.stdout)
    }
}

// ============================================================
// GIT REFERENCES
// ============================================================

pub fn make_ref(
    kind: &str,
    agent: &str,
    sequence: u64,
) -> Result<String, String> {
    if !valid_kind(kind) {
        return Err("INVALID_KIND".into());
    }

    if !valid_agent(agent) {
        return Err("INVALID_AGENT".into());
    }

    Ok(format!(
        "refs/{}/{}/{:020}",
        kind,
        agent,
        sequence
    ))
}

pub fn valid_kind(kind: &str) -> bool {
    matches!(
        kind,
        "transmissions"
            | "toggles"
            | "signals"
            | "queries"
    )
}

pub fn valid_agent(agent: &str) -> bool {
    !agent.is_empty()
        && agent.bytes().all(|b| {
            b.is_ascii_alphanumeric()
                || b == b'_'
                || b == b'-'
        })
}

pub fn valid_oid(oid: &str) -> bool {
    matches!(oid.len(), 40 | 64)
        && oid.bytes().all(|b| {
            b.is_ascii_digit()
                || (b'a'..=b'f').contains(&b)
        })
}

// ============================================================
// 0F–0C — QUERY / TTL
// ============================================================

#[derive(Debug, Clone)]
pub struct Query {
    pub query_id: String,
    pub src: String,
    pub origin: String,
    pub target: Vec<String>,
    pub scope: Vec<String>,
    pub ttl: u64,
    pub created_at: u64,
    pub return_ref: String,
}

pub fn expired(
    created_at: u64,
    ttl: u64,
) -> bool {
    now().saturating_sub(created_at) >= ttl
}

pub fn now() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_secs()
}

// ============================================================
// 0B–0A — BOUNDARIES / EXECUTION
// ============================================================

#[derive(Debug, Clone, Copy)]
pub struct Authorization {
    pub read: bool,
    pub write: bool,
    pub push: bool,
    pub toggle: bool,
}

impl Authorization {
    pub const READ_ONLY: Self = Self {
        read: true,
        write: false,
        push: false,
        toggle: false,
    };

    pub fn can_publish(self) -> bool {
        self.write && self.push
    }
}

// ============================================================
// 09–03 — INFORMATION / SRC
// ============================================================

#[derive(Debug, Clone)]
pub struct Information {
    pub src: Vec<u8>,
    pub src_ref: String,
    pub ctx: Vec<u8>,
    pub note_ref: String,
    pub blob_id: String,
    pub history: Vec<String>,
    pub residual: Vec<Vec<u8>>,
}

impl Information {
    pub fn new(src: &[u8]) -> Self {
        Self {
            src: src.to_vec(),
            src_ref: String::new(),
            ctx: Vec::new(),
            note_ref: String::new(),
            blob_id: String::new(),
            history: Vec::new(),
            residual: Vec::new(),
        }
    }

    pub fn src(&self) -> &[u8] {
        &self.src
    }
}

// ============================================================
// 02 — SHARED STRUCTURES
// ============================================================

pub const HISTORY: &str = ".githistory";
pub const IGNORE: &str = ".gitignore";
pub const BLOB: &str = "blob";
pub const NOTE: &str = "refs/notes/";
pub const KEEP: &str = ".gitkeep";

pub const BARE: &str = "bare";

pub const TRANSMISSION_REF: &str =
    "refs/transmissions/";

pub const TOGGLE_REF: &str =
    "refs/toggles/";

pub const SIGNAL_REF: &str =
    "refs/signals/";

pub const QUERY_REF: &str =
    "refs/queries/";

pub const BASE85: &str = concat!(
    "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "abcdefghijklmnopqrstuvwxyz",
    "!#$%&()*+-;<=>?@^_`{|}~"
);

pub const BASE15: &str =
    "0123456789ABCDE";

pub const LF: u8 = 0x0A;
pub const TAB: u8 = 0x09;
pub const SPACE: u8 = 0x20;

// ============================================================
// 01 — DOMAINS
// ============================================================

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
#[repr(u8)]
pub enum Indent {
    I8 = 8,
    I4 = 4,
    I2 = 2,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
#[repr(u8)]
pub enum Truth2 {
    T = 0b11,
    F = 0b10,
    R = 0b01,
    U = 0b00,
}

impl Truth2 {
    pub fn from_bits(bits: u8) -> Self {
        match bits & 0b11 {
            0b11 => Self::T,
            0b10 => Self::F,
            0b01 => Self::R,
            _ => Self::U,
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Tfu {
    U,
    F,
    T,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum State {
    U,
    One,
    Zero,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
#[repr(u8)]
pub enum Bit {
    One = 1,
    Zero = 0,
}

impl Bit {
    pub fn flip(self) -> Self {
        match self {
            Self::One => Self::Zero,
            Self::Zero => Self::One,
        }
    }

    pub fn from_bool(value: bool) -> Self {
        if value {
            Self::One
        } else {
            Self::Zero
        }
    }
}

// ============================================================
// IMPORT
// ============================================================

use std::time::{
    SystemTime,
    UNIX_EPOCH,
};

use std::process::{
    Command,
    Stdio,
};

use std::path::PathBuf;
use std::io::Write;
use std::collections::HashMap;
