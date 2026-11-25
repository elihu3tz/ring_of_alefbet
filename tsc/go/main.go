package main

import (
	"bytes"
	"encoding/binary"
	"encoding/json"
	"errors"
	"fmt"
	"math/big"
	"os/exec"
	"strconv"
	"strings"
	"sync"
	"time"
)

// ============================================================
// 01–02 — DOMAINS / SHARED STRUCTURES
// ============================================================

type Bit uint8
type TFU string
type Truth2 string
type State string
type Indent uint8
type Mode string
type Wrap string
type Code uint8

const (
	T TFU = "T"
	F TFU = "F"
	U TFU = "U"

	TruthU Truth2 = "U"
	TruthR Truth2 = "R"
	TruthF Truth2 = "F"
	TruthT Truth2 = "T"

	State0 State = "0"
	State1 State = "1"
	StateU State = "U"

	Indent2 Indent = 2
	Indent4 Indent = 4
	Indent8 Indent = 8

	ModeSpace Mode = "SPACE"
	ModeTab   Mode = "TAB"

	NoWrap   Wrap = "NO_WRAP"
	SoftWrap Wrap = "SOFT_WRAP"

	SPACE byte = 0x20
	TAB   byte = 0x09
	LF    byte = 0x0A

	KEEP    = ".gitkeep"
	NOTE    = "refs/notes/"
	BLOB    = "blob"
	IGNORE  = ".gitignore"
	HISTORY = ".githistory"
	BARE    = "bare"

	QUERY_REF  = "refs/queries/"
	SIGNAL_REF = "refs/signals/"
	TOGGLE_REF = "refs/toggles/"

	BASE15 = "0123456789ABCDE"

	BASE85 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ" +
		"abcdefghijklmnopqrstuvwxyz" +
		"!#$%&()*+-;<=>?@^_`{|}~"
)

// ============================================================
// 03–09 — SRC / CTX / NOTE / HISTORY / RESIDUAL
// ============================================================

type Information struct {
	SRC      []byte   `json:"SRC"`
	SRCRef   string   `json:"SRC_REF"`
	CTX      []byte   `json:"CTX,omitempty"`
	NoteRef  string   `json:"NOTE_REF,omitempty"`
	BlobID   string   `json:"BLOB_ID,omitempty"`
	History  []string `json:"HISTORY,omitempty"`
	Residual [][]byte `json:"RESIDUAL,omitempty"`
}

type Result[T any] struct {
	Status   TFU      `json:"STATUS"`
	Value    T        `json:"VALUE"`
	Refs     []string `json:"REFS"`
	Residual []any    `json:"RESIDUAL"`
}

func RETURN[T any](
	status TFU,
	value T,
	refs []string,
	residual []any,
) Result[T] {
	return Result[T]{
		Status:   status,
		Value:    value,
		Refs:     append([]string(nil), refs...),
		Residual: append([]any(nil), residual...),
	}
}

func RAW(src []byte) []byte {
	return bytes.Clone(src)
}

// ============================================================
// 0C–0F — GIT QUERY
// ============================================================

type Query struct {
	QueryID   string   `json:"QUERY_ID"`
	SRC       string   `json:"SRC"`
	Origin    string   `json:"ORIGIN"`
	Target    []string `json:"TARGET"`
	Scope     []string `json:"SCOPE"`
	TTL       int64    `json:"TTL"`
	CreatedAt int64    `json:"CREATED_AT"`
	ReturnRef string   `json:"RETURN_REF"`
}

func EXPIRED(createdAt, ttl int64) bool {
	if ttl <= 0 {
		return true
	}

	return time.Now().Unix()-createdAt >= ttl
}

type Dispatch[T any] struct {
	Target   string `json:"TARGET"`
	Sequence int    `json:"SEQUENCE"`
	SRC      T      `json:"SRC"`
}

func FAN_OUT[T any](
	src T,
	targets []string,
	clone func(T) T,
) []Dispatch[T] {
	out := make([]Dispatch[T], 0, len(targets))

	for sequence, target := range targets {
		out = append(out, Dispatch[T]{
			Target:   target,
			Sequence: sequence,
			SRC:      clone(src),
		})
	}

	return out
}

type Response[T any] struct {
	QueryID  string `json:"QUERY_ID"`
	Origin   string `json:"ORIGIN"`
	Sequence uint64 `json:"SEQUENCE"`
	Value    T      `json:"VALUE"`
	Status   TFU    `json:"STATUS"`
	Ref      string `json:"REF"`
}

func FAN_IN[T any](
	queryID string,
	responses []Response[T],
) []Response[T] {
	out := make([]Response[T], 0)

	for _, response := range responses {
		if response.QueryID == queryID {
			out = append(out, response)
		}
	}

	return out
}

// ============================================================
// 10–15 — GIT BARE / SIGNAL
// ============================================================

type Signal struct {
	SignalID string   `json:"SIGNAL_ID"`
	QueryID  string   `json:"QUERY_ID"`
	Origin   string   `json:"ORIGIN"`
	Target   []string `json:"TARGET"`
	SRCRef   string   `json:"SRC_REF"`
	BlobID   string   `json:"BLOB_ID"`
	NoteRef  string   `json:"NOTE_REF"`
	Signal   State    `json:"SIGNAL"`
	TTL      int64    `json:"TTL"`
}

// ============================================================
// 16–19 — WHITESPACE / INDENT / RAW SIGNAL
// ============================================================

type Encoding struct {
	Indent Indent `json:"INDENT"`
	Mode   Mode   `json:"MODE"`
	Wrap   Wrap   `json:"WRAP"`
}

type Position struct {
	ByteOffset int    `json:"BYTE_OFFSET"`
	CharOffset int    `json:"CHAR_OFFSET"`
	Column     int    `json:"COLUMN"`
	Indent     Indent `json:"INDENT"`
	TabWidth   Indent `json:"TAB_WIDTH"`
}

func VALID_INDENT(indent Indent) bool {
	return indent == 2 || indent == 4 || indent == 8
}

func VALID_ENCODING(e Encoding) bool {
	return VALID_INDENT(e.Indent) &&
		(e.Mode == ModeSpace || e.Mode == ModeTab) &&
		(e.Wrap == NoWrap || e.Wrap == SoftWrap)
}

func RAW_SIGNAL(signal Bit, indent Indent) []byte {
	if !VALID_INDENT(indent) {
		return nil
	}

	switch signal {
	case 0:
		return bytes.Repeat([]byte{SPACE}, int(indent))
	case 1:
		return []byte{TAB}
	default:
		return nil
	}
}

func READ_SIGNAL(raw []byte, indent Indent) State {
	if !VALID_INDENT(indent) {
		return StateU
	}

	if len(raw) == 1 && raw[0] == TAB {
		return State1
	}

	if len(raw) == int(indent) {
		for _, b := range raw {
			if b != SPACE {
				return StateU
			}
		}

		return State0
	}

	return StateU
}

func RAW_INDENT(e Encoding) []byte {
	if !VALID_ENCODING(e) {
		return nil
	}

	if e.Mode == ModeTab {
		return RAW_SIGNAL(1, e.Indent)
	}

	return RAW_SIGNAL(0, e.Indent)
}

func COLUMN(raw []byte, width Indent, start int) int {
	if !VALID_INDENT(width) || start < 0 {
		return -1
	}

	column := start

	for _, b := range raw {
		switch b {
		case TAB:
			column += int(width) - column%int(width)
		case SPACE:
			column++
		default:
			return column
		}
	}

	return column
}

// ============================================================
// 1C–21 — TOGGLE COMMUNICATION
// ============================================================

type ToggleOperation string

const (
	GET    ToggleOperation = "GET"
	SET0   ToggleOperation = "SET 0"
	SET1   ToggleOperation = "SET 1"
	FLIP   ToggleOperation = "FLIP"
	HOLD   ToggleOperation = "HOLD"
	RET    ToggleOperation = "RETURN"
)

type Toggle struct {
	ToggleID    string          `json:"TOGGLE_ID"`
	QueryID     string          `json:"QUERY_ID"`
	SignalID    string          `json:"SIGNAL_ID"`
	Origin      string          `json:"ORIGIN"`
	Target      string          `json:"TARGET"`
	Station     string          `json:"STATION"`
	StateBefore State           `json:"STATE_BEFORE"`
	Operation   ToggleOperation `json:"OPERATION"`
	Select      State           `json:"SELECT"`
	StateAfter  State           `json:"STATE_AFTER"`
	Residual    State           `json:"RESIDUAL"`
	SRCRef      string          `json:"SRC_REF"`
	ReturnRef   string          `json:"RETURN_REF"`
	TTL         int64           `json:"TTL"`
}

type Transition struct {
	Status      TFU             `json:"STATUS"`
	Operation   ToggleOperation `json:"OPERATION"`
	StateBefore State           `json:"STATE_BEFORE"`
	StateAfter  State           `json:"STATE_AFTER"`
	Residual    State           `json:"RESIDUAL"`
}

func NOT(state State) State {
	switch state {
	case State0:
		return State1
	case State1:
		return State0
	default:
		return StateU
	}
}

func TRANSITION(
	state State,
	operation ToggleOperation,
	authorized bool,
) Transition {
	out := Transition{
		Status:      U,
		Operation:   operation,
		StateBefore: state,
		StateAfter:  state,
		Residual:    state,
	}

	if !authorized {
		return out
	}

	switch operation {
	case SET0:
		out.StateAfter = State0
	case SET1:
		out.StateAfter = State1
	case FLIP:
		out.StateAfter = NOT(state)
	case GET, HOLD, RET:
		out.StateAfter = state
	default:
		return out
	}

	if out.StateAfter != StateU {
		out.Status = T
	}

	return out
}

// In-memory deduplication.
// Durable deduplication requires persistent Git records.

type EventRegister struct {
	mu        sync.Mutex
	processed map[string]Transition
}

func NEW_EVENT_REGISTER() *EventRegister {
	return &EventRegister{
		processed: make(map[string]Transition),
	}
}

func (r *EventRegister) APPLY(
	id string,
	state State,
	operation ToggleOperation,
	authorized bool,
) Transition {
	r.mu.Lock()
	defer r.mu.Unlock()

	if previous, exists := r.processed[id]; exists {
		return previous
	}

	result := TRANSITION(state, operation, authorized)

	if result.Status == T {
		r.processed[id] = result
	}

	return result
}

// ============================================================
// 22–27 — TRANSMISSION ENCODING
//
// I1 I0 M W
//
// I = 00 : INDENT 2
// I = 01 : INDENT 4
// I = 10 : INDENT 8
// I = 11 : RESERVED
//
// M = 0 : SPACE
// M = 1 : TAB
//
// W = 0 : NO_WRAP
// W = 1 : SOFT_WRAP
// ============================================================

type MatrixRow struct {
	Code Code `json:"CODE"`
	Encoding
}

var MATRIX = [...]MatrixRow{
	{0x0, Encoding{2, ModeSpace, NoWrap}},
	{0x1, Encoding{2, ModeSpace, SoftWrap}},
	{0x2, Encoding{2, ModeTab, NoWrap}},
	{0x3, Encoding{2, ModeTab, SoftWrap}},

	{0x4, Encoding{4, ModeSpace, NoWrap}},
	{0x5, Encoding{4, ModeSpace, SoftWrap}},
	{0x6, Encoding{4, ModeTab, NoWrap}},
	{0x7, Encoding{4, ModeTab, SoftWrap}},

	{0x8, Encoding{8, ModeSpace, NoWrap}},
	{0x9, Encoding{8, ModeSpace, SoftWrap}},
	{0xA, Encoding{8, ModeTab, NoWrap}},
	{0xB, Encoding{8, ModeTab, SoftWrap}},
}

var RESERVED = [...]Code{
	0xC, 0xD, 0xE, 0xF,
}

func ENCODE(e Encoding) (Code, error) {
	if !VALID_ENCODING(e) {
		return 0, errors.New("INVALID_ENCODING")
	}

	var i, m, w uint8

	switch e.Indent {
	case 2:
		i = 0b00
	case 4:
		i = 0b01
	case 8:
		i = 0b10
	}

	if e.Mode == ModeTab {
		m = 1
	}

	if e.Wrap == SoftWrap {
		w = 1
	}

	return Code((i << 2) | (m << 1) | w), nil
}

type Decoded struct {
	Status   TFU       `json:"STATUS"`
	Code     Code      `json:"CODE"`
	Encoding *Encoding `json:"ENCODING"`
	Reserved bool      `json:"RESERVED"`
}

func DECODE(code Code) Decoded {
	if code <= 0xB {
		e := MATRIX[int(code)].Encoding

		return Decoded{
			Status:   T,
			Code:     code,
			Encoding: &e,
			Reserved: false,
		}
	}

	return Decoded{
		Status:   U,
		Code:     code,
		Encoding: nil,
		Reserved: code >= 0xC && code <= 0xF,
	}
}

func BIN4(code Code) string {
	return fmt.Sprintf("%04b", code)
}

func BIN(b byte) string {
	return fmt.Sprintf("%08b", b)
}

func HEX(b byte) string {
	return fmt.Sprintf("%02X", b)
}

// WRAP is metadata.
// SOFT_WRAP does not insert LF into SRC.

type Transmission struct {
	TransmissionID string   `json:"TRANSMISSION_ID"`
	QueryID        string   `json:"QUERY_ID"`
	SignalID       string   `json:"SIGNAL_ID"`
	ToggleID       string   `json:"TOGGLE_ID"`
	Origin         string   `json:"ORIGIN"`
	Target         []string `json:"TARGET"`
	SRCRef         string   `json:"SRC_REF"`
	BlobID         string   `json:"BLOB_ID"`
	NoteRef        string   `json:"NOTE_REF"`
	Encoding
	Code       Code   `json:"CODE"`
	ByteLength int    `json:"BYTE_LENGTH"`
	Sequence   uint64 `json:"SEQUENCE"`
	TTL        int64  `json:"TTL"`
	ReturnRef  string `json:"RETURN_REF"`
}

// ============================================================
// 28 — TRANSMISSION TOGGLES
// ============================================================

type EncodingOperation string

const (
	TOGGLE_MODE     EncodingOperation = "TOGGLE_MODE"
	TOGGLE_WRAP     EncodingOperation = "TOGGLE_WRAP"
	NEXT_INDENT     EncodingOperation = "NEXT_INDENT"
	PREVIOUS_INDENT EncodingOperation = "PREVIOUS_INDENT"
	SET_INDENT_2    EncodingOperation = "SET_INDENT_2"
	SET_INDENT_4    EncodingOperation = "SET_INDENT_4"
	SET_INDENT_8    EncodingOperation = "SET_INDENT_8"
	HOLD_ENCODING   EncodingOperation = "HOLD"
)

type EncodingTransition struct {
	Status      TFU               `json:"STATUS"`
	Operation   EncodingOperation `json:"OPERATION"`
	StateBefore Encoding          `json:"STATE_BEFORE"`
	StateAfter  Encoding          `json:"STATE_AFTER"`
	Residual    Encoding          `json:"RESIDUAL"`
	Code        *Code             `json:"CODE"`
	Raw         []byte            `json:"RAW"`
}

func TOGGLE_ENCODING(
	state Encoding,
	operation EncodingOperation,
	authorized bool,
) EncodingTransition {
	out := EncodingTransition{
		Status:      U,
		Operation:   operation,
		StateBefore: state,
		StateAfter:  state,
		Residual:    state,
	}

	if !VALID_ENCODING(state) {
		return out
	}

	beforeCode, _ := ENCODE(state)
	out.Code = &beforeCode

	if !authorized {
		return out
	}

	next := state

	switch operation {
	case TOGGLE_MODE:
		if state.Mode == ModeSpace {
			next.Mode = ModeTab
		} else {
			next.Mode = ModeSpace
		}

	case TOGGLE_WRAP:
		if state.Wrap == NoWrap {
			next.Wrap = SoftWrap
		} else {
			next.Wrap = NoWrap
		}

	case NEXT_INDENT:
		next.Indent = map[Indent]Indent{
			2: 4,
			4: 8,
			8: 2,
		}[state.Indent]

	case PREVIOUS_INDENT:
		next.Indent = map[Indent]Indent{
			2: 8,
			4: 2,
			8: 4,
		}[state.Indent]

	case SET_INDENT_2:
		next.Indent = 2

	case SET_INDENT_4:
		next.Indent = 4

	case SET_INDENT_8:
		next.Indent = 8

	case HOLD_ENCODING:

	default:
		return out
	}

	code, err := ENCODE(next)

	if err != nil {
		return out
	}

	out.Status = T
	out.StateAfter = next
	out.Code = &code
	out.Raw = RAW_INDENT(next)

	return out
}

// ============================================================
// EXIT CODE — UINT8 / STATUS — UINT16
// ============================================================

type ExitResult struct {
	ExitCode    uint8  `json:"EXIT_CODE"`
	ExitBefore  Bit    `json:"EXIT_BEFORE"`
	ExitAfter   Bit    `json:"EXIT_AFTER"`
	Status      uint16 `json:"STATUS"`
	StatusBit15 Bit    `json:"STATUS_BIT_15"`
	Residual    Bit    `json:"RESIDUAL"`
}

func EXIT_CODE(code int64) uint8 {
	return uint8(code & 0xFF)
}

func EXIT(
	k Bit,
	status uint16,
	code int64,
) (ExitResult, error) {
	if k > 1 {
		return ExitResult{}, errors.New("INVALID_BIT")
	}

	return ExitResult{
		ExitCode:    EXIT_CODE(code),
		ExitBefore:  k,
		ExitAfter:   1 - k,
		Status:      (status & 0x7FFF) | (uint16(k) << 15),
		StatusBit15: k,
		Residual:    k,
	}, nil
}

func MSB8(value uint8) Bit {
	return Bit((value >> 7) & 1)
}

func MSB16(value uint16) Bit {
	return Bit((value >> 15) & 1)
}

func LSB(value uint64) Bit {
	return Bit(value & 1)
}

// ============================================================
// BASE15 / BASE85 — NUMERIC RADIX
// ============================================================

func RADIX(value *big.Int, alphabet string) (string, error) {
	if value == nil || value.Sign() < 0 || len(alphabet) < 2 {
		return "", errors.New("INVALID_RADIX")
	}

	n := new(big.Int).Set(value)
	base := big.NewInt(int64(len(alphabet)))
	remainder := new(big.Int)

	var out []byte

	for {
		n.QuoRem(n, base, remainder)
		out = append(out, alphabet[remainder.Int64()])

		if n.Sign() == 0 {
			break
		}
	}

	for i, j := 0, len(out)-1; i < j; i, j = i+1, j-1 {
		out[i], out[j] = out[j], out[i]
	}

	return string(out), nil
}

func UNRADIX(src string, alphabet string) (*big.Int, error) {
	if src == "" || len(alphabet) < 2 {
		return nil, errors.New("INVALID_RADIX")
	}

	out := new(big.Int)
	base := big.NewInt(int64(len(alphabet)))

	for i := 0; i < len(src); i++ {
		index := strings.IndexByte(alphabet, src[i])

		if index < 0 {
			return nil, errors.New("INVALID_DIGIT")
		}

		out.Mul(out, base)
		out.Add(out, big.NewInt(int64(index)))
	}

	return out, nil
}

func ENCODE15(value uint64) string {
	out, _ := RADIX(new(big.Int).SetUint64(value), BASE15)
	return out
}

func ENCODE85(value uint64) string {
	out, _ := RADIX(new(big.Int).SetUint64(value), BASE85)
	return out
}

func DECODE15(value string) (*big.Int, error) {
	return UNRADIX(value, BASE15)
}

func DECODE85(value string) (*big.Int, error) {
	return UNRADIX(value, BASE85)
}

// ============================================================
// TX_BITS — LAYER 1
//
// FRAME:
// [HEAD 1B][LEN 4B BE][BODY LEN bytes][CHK 1B]
//
// HEAD:
// [ID6][TRUTH2]
//
// ID6:
// 0x00..0x3D : 62 IDs
// 0x3E..0x3F : RESERVED
//
// TRUTH2:
// 00 = U
// 01 = R
// 10 = F
// 11 = T
//
// CHK = XOR of every preceding byte.
// XOR is an error-detection checksum, not authentication.
// ============================================================

var T2_BITS = map[Truth2]byte{
	TruthU: 0b00,
	TruthR: 0b01,
	TruthF: 0b10,
	TruthT: 0b11,
}

var BITS_T2 = [...]Truth2{
	TruthU,
	TruthR,
	TruthF,
	TruthT,
}

func NOT2(truth Truth2) Truth2 {
	switch truth {
	case TruthT:
		return TruthF
	case TruthF:
		return TruthT
	default:
		return truth
	}
}

func HEAD(id6 int, truth Truth2) (byte, error) {
	if id6 < 0 || id6 > 63 {
		return 0, errors.New("INVALID_ID6")
	}

	t, exists := T2_BITS[truth]

	if !exists {
		return 0, errors.New("INVALID_TRUTH2")
	}

	return byte(id6<<2) | t, nil
}

type Header struct {
	ID6      uint8  `json:"ID6"`
	Truth    Truth2 `json:"TRUTH"`
	Reserved bool   `json:"RESERVED"`
}

func READ_HEAD(head byte) Header {
	id := head >> 2

	return Header{
		ID6:      id,
		Truth:    BITS_T2[head&0b11],
		Reserved: id >= 0x3E,
	}
}

func XOR(src []byte) byte {
	var result byte

	for _, b := range src {
		result ^= b
	}

	return result
}

func FRAME(
	id6 int,
	truth Truth2,
	body []byte,
) ([]byte, error) {
	if uint64(len(body)) > 0xFFFFFFFF {
		return nil, errors.New("LEN")
	}

	head, err := HEAD(id6, truth)

	if err != nil {
		return nil, err
	}

	out := make([]byte, 6+len(body))

	out[0] = head

	binary.BigEndian.PutUint32(
		out[1:5],
		uint32(len(body)),
	)

	copy(out[5:], body)

	out[len(out)-1] = XOR(out[:len(out)-1])

	return out, nil
}

type Unframed struct {
	Status   TFU    `json:"STATUS"`
	ID6      *uint8 `json:"ID6"`
	Truth    Truth2 `json:"TRUTH"`
	Reserved bool   `json:"RESERVED"`
	Body     []byte `json:"BODY"`
	Why      string `json:"WHY"`
	Residual []byte `json:"RESIDUAL,omitempty"`
}

func UNFRAME(src []byte) Unframed {
	if len(src) < 6 {
		return Unframed{
			Status:   U,
			Truth:    TruthU,
			Why:      "shorter than HEAD+LEN+CHK",
			Residual: RAW(src),
		}
	}

	length := binary.BigEndian.Uint32(src[1:5])

	if uint64(len(src)) != uint64(length)+6 {
		return Unframed{
			Status: U,
			Truth:  TruthU,
			Why: fmt.Sprintf(
				"LEN says %d, %d body bytes came",
				length,
				len(src)-6,
			),
			Residual: RAW(src),
		}
	}

	header := READ_HEAD(src[0])
	checksum := XOR(src[:len(src)-1])
	received := src[len(src)-1]

	if checksum != received {
		return Unframed{
			Status:   F,
			ID6:      &header.ID6,
			Truth:    header.Truth,
			Reserved: header.Reserved,
			Why: fmt.Sprintf(
				"CHK %02X != %02X",
				checksum,
				received,
			),
			Residual: RAW(src),
		}
	}

	return Unframed{
		Status:   T,
		ID6:      &header.ID6,
		Truth:    header.Truth,
		Reserved: header.Reserved,
		Body:     RAW(src[5 : 5+int(length)]),
	}
}

// ============================================================
// TX_BITS — LAYER 2
//
// BYTE -> 8 symbols MSB-first -> LF
//
// 0 = SPACE x INDENT
// 1 = TAB
//
// INDENT = 2 | 4 | 8
// ============================================================

func BYTE_TO_LINE(b byte, indent Indent) []byte {
	if !VALID_INDENT(indent) {
		return nil
	}

	out := make([]byte, 0, 8*int(indent)+1)

	for i := 7; i >= 0; i-- {
		bit := Bit((b >> i) & 1)

		out = append(
			out,
			RAW_SIGNAL(bit, indent)...,
		)
	}

	return append(out, LF)
}

func TRANSMIT(src []byte, indent Indent) []byte {
	if !VALID_INDENT(indent) {
		return nil
	}

	var out bytes.Buffer

	for _, b := range src {
		out.Write(BYTE_TO_LINE(b, indent))
	}

	return out.Bytes()
}

type ReadByte struct {
	Status TFU    `json:"STATUS"`
	Value  *uint8 `json:"VALUE"`
	Raw    []byte `json:"RAW"`
}

func LINE_TO_BYTE(line []byte, indent Indent) ReadByte {
	out := ReadByte{
		Status: U,
		Raw:    RAW(line),
	}

	if !VALID_INDENT(indent) {
		return out
	}

	var value byte
	count := 0

	for i := 0; i < len(line); {
		switch line[i] {
		case TAB:
			if count >= 8 {
				return out
			}

			value = (value << 1) | 1
			count++
			i++

		case SPACE:
			start := i

			for i < len(line) && line[i] == SPACE {
				i++
			}

			run := i - start

			if run%int(indent) != 0 {
				return out
			}

			zeros := run / int(indent)

			if count+zeros > 8 {
				return out
			}

			for j := 0; j < zeros; j++ {
				value <<= 1
				count++
			}

		default:
			return out
		}
	}

	if count != 8 {
		return out
	}

	out.Status = T
	out.Value = &value

	return out
}

type Received struct {
	Status   TFU        `json:"STATUS"`
	Bytes    []ReadByte `json:"BYTES"`
	Frame    *Unframed  `json:"FRAME"`
	Residual []byte     `json:"RESIDUAL,omitempty"`
}

func RECEIVE(stream []byte, indent Indent) Received {
	out := Received{
		Status: U,
		Bytes:  make([]ReadByte, 0),
	}

	if !VALID_INDENT(indent) {
		out.Residual = RAW(stream)
		return out
	}

	start := 0
	hasU := false

	for i, b := range stream {
		if b != LF {
			continue
		}

		value := LINE_TO_BYTE(
			stream[start:i],
			indent,
		)

		out.Bytes = append(out.Bytes, value)

		if value.Status == U {
			hasU = true
		}

		start = i + 1
	}

	if start < len(stream) {
		out.Bytes = append(out.Bytes, ReadByte{
			Status: U,
			Raw:    RAW(stream[start:]),
		})

		hasU = true
	}

	if hasU {
		out.Residual = RAW(stream)
		return out
	}

	decoded := make([]byte, 0, len(out.Bytes))

	for _, b := range out.Bytes {
		decoded = append(decoded, *b.Value)
	}

	frame := UNFRAME(decoded)

	out.Status = frame.Status
	out.Frame = &frame

	if frame.Status != T {
		out.Residual = RAW(stream)
	}

	return out
}

// ============================================================
// TX_BITS — ENCODING FRAME
// ============================================================

type WireFrame struct {
	Encoding
	Code       Code   `json:"CODE"`
	Header     Header `json:"HEADER"`
	Frame      []byte `json:"FRAME"`
	Wire       []byte `json:"WIRE"`
	ByteLength int    `json:"BYTE_LENGTH"`
}

func ENCODE_TRANSMISSION(
	id6 int,
	truth Truth2,
	body []byte,
	encoding Encoding,
) (WireFrame, error) {
	code, err := ENCODE(encoding)

	if err != nil {
		return WireFrame{}, err
	}

	frame, err := FRAME(id6, truth, body)

	if err != nil {
		return WireFrame{}, err
	}

	wire := TRANSMIT(frame, encoding.Indent)

	return WireFrame{
		Encoding:   encoding,
		Code:       code,
		Header:     READ_HEAD(frame[0]),
		Frame:      frame,
		Wire:       wire,
		ByteLength: len(wire),
	}, nil
}

func DECODE_TRANSMISSION(wire WireFrame) Received {
	code, err := ENCODE(wire.Encoding)

	if err != nil || code != wire.Code {
		return Received{
			Status:   U,
			Residual: RAW(wire.Wire),
		}
	}

	return RECEIVE(wire.Wire, wire.Indent)
}

// ============================================================
// 29–2A — HISTORY / RESIDUAL
//
// In-memory register.
// Persistent history uses reachable Git objects.
// ============================================================

type HistoryRecord struct {
	Sequence uint64 `json:"SEQUENCE"`
	Kind     string `json:"KIND"`
	Ref      string `json:"REF"`
	Raw      []byte `json:"RAW"`
	Time     int64  `json:"TIME"`
}

type HistoryRegister struct {
	mu      sync.RWMutex
	records []HistoryRecord
}

func (h *HistoryRegister) APPEND(
	kind string,
	ref string,
	raw []byte,
) uint64 {
	h.mu.Lock()
	defer h.mu.Unlock()

	sequence := uint64(len(h.records))

	h.records = append(h.records, HistoryRecord{
		Sequence: sequence,
		Kind:     kind,
		Ref:      ref,
		Raw:      RAW(raw),
		Time:     time.Now().Unix(),
	})

	return sequence
}

func (h *HistoryRegister) GET(
	index uint64,
) Result[HistoryRecord] {
	h.mu.RLock()
	defer h.mu.RUnlock()

	if index >= uint64(len(h.records)) {
		return RETURN(
			U,
			HistoryRecord{},
			nil,
			nil,
		)
	}

	record := h.records[index]
	record.Raw = RAW(record.Raw)

	return RETURN(
		T,
		record,
		[]string{record.Ref},
		nil,
	)
}

func (h *HistoryRegister) QUERY(
	predicate func(HistoryRecord) bool,
) []HistoryRecord {
	h.mu.RLock()

	snapshot := make([]HistoryRecord, len(h.records))

	for i, record := range h.records {
		record.Raw = RAW(record.Raw)
		snapshot[i] = record
	}

	h.mu.RUnlock()

	var out []HistoryRecord

	for _, record := range snapshot {
		if predicate(record) {
			out = append(out, record)
		}
	}

	return out
}

// ============================================================
// GIT BARE — CONCRETE GIT TRANSPORT
//
// Requires:
//   git executable
//   authorized bare repository
//   authorized remote
//
// Custom refs may be rejected by the remote.
// No force-push.
// No merge.
// No checkout.
// ============================================================

type GitBare struct {
	Directory string
	Remote    string
	Agent     string
}

type GitRef struct {
	Ref string `json:"REF"`
	OID string `json:"OID"`
}

func (g GitBare) git(
	input []byte,
	args ...string,
) ([]byte, error) {
	full := append(
		[]string{"--git-dir", g.Directory},
		args...,
	)

	cmd := exec.Command("git", full...)

	if input != nil {
		cmd.Stdin = bytes.NewReader(input)
	}

	var stderr bytes.Buffer
	cmd.Stderr = &stderr

	out, err := cmd.Output()

	if err != nil {
		return out, fmt.Errorf(
			"%w: %s",
			err,
			strings.TrimSpace(stderr.String()),
		)
	}

	return out, nil
}

func VALID_AGENT(agent string) bool {
	if agent == "" {
		return false
	}

	for _, r := range agent {
		if !((r >= 'A' && r <= 'Z') ||
			(r >= 'a' && r <= 'z') ||
			(r >= '0' && r <= '9') ||
			r == '_' ||
			r == '-') {
			return false
		}
	}

	return true
}

func REF(
	kind string,
	agent string,
	sequence uint64,
) (string, error) {
	if !VALID_AGENT(agent) {
		return "", errors.New("INVALID_AGENT")
	}

	switch kind {
	case "signals", "toggles", "queries", "transmissions":
	default:
		return "", errors.New("INVALID_KIND")
	}

	return fmt.Sprintf(
		"refs/%s/%s/%020d",
		kind,
		agent,
		sequence,
	), nil
}

func VALID_OID(oid string) bool {
	if len(oid) != 40 && len(oid) != 64 {
		return false
	}

	for _, r := range oid {
		if !((r >= '0' && r <= '9') ||
			(r >= 'a' && r <= 'f')) {
			return false
		}
	}

	return true
}

func (g GitBare) WRITE_BLOB(raw []byte) (string, error) {
	out, err := g.git(
		raw,
		"hash-object",
		"-w",
		"--stdin",
	)

	if err != nil {
		return "", err
	}

	oid := strings.TrimSpace(string(out))

	if !VALID_OID(oid) {
		return "", errors.New("INVALID_OID")
	}

	return oid, nil
}

func (g GitBare) READ_BLOB(oid string) ([]byte, error) {
	if !VALID_OID(oid) {
		return nil, errors.New("INVALID_OID")
	}

	return g.git(nil, "cat-file", "blob", oid)
}

func (g GitBare) READ_REF(ref string) (string, error) {
	out, err := g.git(
		nil,
		"show-ref",
		"--verify",
		"--hash",
		ref,
	)

	if err != nil {
		return "", err
	}

	return strings.TrimSpace(string(out)), nil
}

func (g GitBare) CREATE_REF(
	ref string,
	oid string,
) error {
	if !VALID_OID(oid) {
		return errors.New("INVALID_OID")
	}

	if _, err := g.git(
		nil,
		"check-ref-format",
		ref,
	); err != nil {
		return err
	}

	zero := strings.Repeat("0", len(oid))

	_, err := g.git(
		nil,
		"update-ref",
		ref,
		oid,
		zero,
	)

	return err
}

func (g GitBare) PUSH_REF(ref string) error {
	if g.Remote == "" {
		return errors.New("REMOTE_UNAVAILABLE")
	}

	if _, err := g.git(
		nil,
		"check-ref-format",
		ref,
	); err != nil {
		return err
	}

	_, err := g.git(
		nil,
		"push",
		"--",
		g.Remote,
		ref+":"+ref,
	)

	return err
}

func (g GitBare) POLL(kind string) ([]GitRef, error) {
	switch kind {
	case "signals", "toggles", "queries", "transmissions":
	default:
		return nil, errors.New("INVALID_KIND")
	}

	out, err := g.git(
		nil,
		"ls-remote",
		"--refs",
		"--",
		g.Remote,
		"refs/"+kind+"/*",
	)

	if err != nil {
		return nil, err
	}

	var refs []GitRef

	for _, line := range strings.Split(string(out), "\n") {
		fields := strings.Fields(line)

		if len(fields) != 2 {
			continue
		}

		refs = append(refs, GitRef{
			OID: fields[0],
			Ref: fields[1],
		})
	}

	return refs, nil
}

func (g GitBare) PUSH(
	kind string,
	sequence uint64,
	raw []byte,
	authorized bool,
) Result[string] {
	if !authorized {
		return RETURN(
			U,
			"",
			nil,
			[]any{RAW(raw), "NOT_AUTHORIZED"},
		)
	}

	ref, err := REF(kind, g.Agent, sequence)

	if err != nil {
		return RETURN(
			U,
			"",
			nil,
			[]any{RAW(raw), err.Error()},
		)
	}

	oid, err := g.WRITE_BLOB(raw)

	if err != nil {
		return RETURN(
			U,
			"",
			[]string{ref},
			[]any{RAW(raw), err.Error()},
		)
	}

	if err := g.CREATE_REF(ref, oid); err != nil {
		return RETURN(
			U,
			oid,
			[]string{ref},
			[]any{RAW(raw), err.Error()},
		)
	}

	if err := g.PUSH_REF(ref); err != nil {
		return RETURN(
			U,
			oid,
			[]string{ref},
			[]any{RAW(raw), err.Error()},
		)
	}

	return RETURN(
		T,
		oid,
		[]string{ref},
		nil,
	)
}

func (g GitBare) FETCH_REF(ref string) error {
	if _, err := g.git(
		nil,
		"check-ref-format",
		ref,
	); err != nil {
		return err
	}

	_, err := g.git(
		nil,
		"fetch",
		"--no-tags",
		"--",
		g.Remote,
		ref+":"+ref,
	)

	return err
}

// ============================================================
// GIT NOTE — INDEPENDENT AGENT REFERENCES
// ============================================================

func (g GitBare) APPEND_NOTE(
	oid string,
	raw []byte,
	authorized bool,
) Result[string] {
	if !authorized || !VALID_AGENT(g.Agent) ||
		!VALID_OID(oid) {
		return RETURN(
			U,
			"",
			nil,
			[]any{RAW(raw)},
		)
	}

	ref := NOTE + g.Agent

	_, err := g.git(
		raw,
		"notes",
		"--ref="+ref,
		"append",
		"-F",
		"-",
		oid,
	)

	if err != nil {
		return RETURN(
			U,
			oid,
			[]string{ref},
			[]any{RAW(raw), err.Error()},
		)
	}

	if err := g.PUSH_REF(ref); err != nil {
		return RETURN(
			U,
			oid,
			[]string{ref},
			[]any{RAW(raw), err.Error()},
		)
	}

	return RETURN(
		T,
		oid,
		[]string{ref},
		nil,
	)
}

// Notes contain communication metadata.
// Exact whitespace payloads remain in separate raw blobs.

// ============================================================
// GIT TRANSMISSION
// ============================================================

func (g GitBare) BROADCAST(
	sequence uint64,
	id6 int,
	truth Truth2,
	body []byte,
	encoding Encoding,
	authorized bool,
) Result[Transmission] {
	if !authorized {
		return RETURN(
			U,
			Transmission{},
			nil,
			[]any{RAW(body), "NOT_AUTHORIZED"},
		)
	}

	wire, err := ENCODE_TRANSMISSION(
		id6,
		truth,
		body,
		encoding,
	)

	if err != nil {
		return RETURN(
			U,
			Transmission{},
			nil,
			[]any{RAW(body), err.Error()},
		)
	}

	payload := g.PUSH(
		"signals",
		sequence,
		wire.Wire,
		authorized,
	)

	frame := Transmission{
		TransmissionID: fmt.Sprintf(
			"%s/%020d",
			g.Agent,
			sequence,
		),
		Origin:     g.Agent,
		BlobID:     payload.Value,
		NoteRef:    NOTE + g.Agent,
		Encoding:   encoding,
		Code:       wire.Code,
		ByteLength: len(wire.Wire),
		Sequence:   sequence,
	}

	if payload.Status != T {
		return RETURN(
			U,
			frame,
			payload.Refs,
			payload.Residual,
		)
	}

	metadata, err := json.Marshal(frame)

	if err != nil {
		return RETURN(
			U,
			frame,
			payload.Refs,
			[]any{err.Error()},
		)
	}

	meta := g.PUSH(
		"transmissions",
		sequence,
		metadata,
		authorized,
	)

	refs := append(
		append([]string(nil), payload.Refs...),
		meta.Refs...,
	)

	if meta.Status != T {
		return RETURN(
			U,
			frame,
			refs,
			meta.Residual,
		)
	}

	return RETURN(
		T,
		frame,
		refs,
		nil,
	)
}

func (g GitBare) RECEIVE_REF(
	metadataRef string,
) Result[Received] {
	if err := g.FETCH_REF(metadataRef); err != nil {
		return RETURN(
			U,
			Received{},
			[]string{metadataRef},
			[]any{err.Error()},
		)
	}

	oid, err := g.READ_REF(metadataRef)

	if err != nil {
		return RETURN(
			U,
			Received{},
			[]string{metadataRef},
			[]any{err.Error()},
		)
	}

	raw, err := g.READ_BLOB(oid)

	if err != nil {
		return RETURN(
			U,
			Received{},
			[]string{metadataRef},
			[]any{err.Error()},
		)
	}

	var frame Transmission

	if err := json.Unmarshal(raw, &frame); err != nil {
		return RETURN(
			U,
			Received{},
			[]string{metadataRef},
			[]any{RAW(raw), err.Error()},
		)
	}

	signalRef, err := REF(
		"signals",
		frame.Origin,
		frame.Sequence,
	)

	if err != nil {
		return RETURN(
			U,
			Received{},
			[]string{metadataRef},
			[]any{RAW(raw), err.Error()},
		)
	}

	refs := []string{metadataRef, signalRef}

	if err := g.FETCH_REF(signalRef); err != nil {
		return RETURN(
			U,
			Received{},
			refs,
			[]any{RAW(raw), err.Error()},
		)
	}

	signalOID, err := g.READ_REF(signalRef)

	if err != nil || signalOID != frame.BlobID {
		return RETURN(
			U,
			Received{},
			refs,
			[]any{RAW(raw), signalOID, frame.BlobID},
		)
	}

	wire, err := g.READ_BLOB(signalOID)

	if err != nil {
		return RETURN(
			U,
			Received{},
			refs,
			[]any{RAW(raw), err.Error()},
		)
	}

	code, err := ENCODE(frame.Encoding)

	if err != nil ||
		code != frame.Code ||
		len(wire) != frame.ByteLength {
		return RETURN(
			U,
			Received{},
			refs,
			[]any{RAW(raw), RAW(wire)},
		)
	}

	received := RECEIVE(wire, frame.Indent)

	return RETURN(
		received.Status,
		received,
		refs,
		nil,
	)
}

// ============================================================
// DISPLAY / RAW GEOMETRY
// ============================================================

func SHOW(stream []byte) string {
	var out strings.Builder

	for _, b := range stream {
		switch b {
		case TAB:
			out.WriteString("→")
		case SPACE:
			out.WriteString("·")
		case LF:
			out.WriteString("↵\n")
		default:
			out.WriteString("?")
		}
	}

	return out.String()
}

func HEX_BYTES(src []byte) string {
	out := make([]string, len(src))

	for i, b := range src {
		out[i] = HEX(b)
	}

	return strings.Join(out, " ")
}

func PRINT_JSON(value any) {
	// Explicit numeric radix encoding is BASE15 / BASE85.
	// Go's default JSON representation of []byte is Base64.
	// Convert byte slices to numeric arrays before JSON output
	// when raw byte data is included in a returned structure.

	raw, err := json.MarshalIndent(value, "", "  ")

	if err != nil {
		fmt.Println(err)
		return
	}

	fmt.Println(string(raw))
}

func BYTE_ARRAY(raw []byte) []uint16 {
	out := make([]uint16, len(raw))

	for i, b := range raw {
		out[i] = uint16(b)
	}

	return out
}

// ============================================================
// SELF-TEST — NO REMOTE OPERATIONS
// ============================================================

func ASSERT(condition bool, label string) {
	if !condition {
		panic(label)
	}
}

func SELF_TEST() {
	body := []byte("CHNK|ג|ב|ping")

	frame, err := FRAME(3, TruthT, body)

	ASSERT(err == nil, "FRAME")

	wire := TRANSMIT(frame, 4)

	header := READ_HEAD(frame[0])

	fmt.Println("FRAME HEX :", HEX_BYTES(frame))
	fmt.Println("HEAD BITS :", BIN(frame[0]))
	fmt.Println("ID6       :", header.ID6)
	fmt.Println("TRUTH     :", header.Truth)
	fmt.Println("WIRE BYTES:", len(wire))
	fmt.Println("LINES     :", len(frame))

	lines := strings.Split(SHOW(wire), "\n")

	fmt.Println("FIRST TWO LINES:")
	fmt.Println(strings.Join(lines[:2], "\n"))

	// 01 — CLEAN

	ok := RECEIVE(wire, 4)

	ASSERT(ok.Status == T, "CLEAN_STATUS")
	ASSERT(ok.Frame != nil, "CLEAN_FRAME")
	ASSERT(bytes.Equal(ok.Frame.Body, body), "CLEAN_BODY")

	fmt.Println(
		"01 CLEAN:",
		ok.Status,
		string(ok.Frame.Body),
	)

	// 02 — TORN LINE

	lineStart := 0
	seen := 0

	for i, b := range wire {
		if b == LF {
			seen++
			lineStart = i + 1
		}

		if seen == 5 {
			break
		}
	}

	bad := make([]byte, 0, len(wire))

	bad = append(bad, wire[:lineStart]...)
	bad = append(bad, TAB, SPACE)
	bad = append(bad, wire[lineStart+2:]...)

	u := RECEIVE(bad, 4)

	ASSERT(u.Status == U, "TORN_LINE")

	var unknown []int

	for i, b := range u.Bytes {
		if b.Status == U {
			unknown = append(unknown, i)
		}
	}

	fmt.Println(
		"02 TORN LINE:",
		u.Status,
		unknown,
	)

	// 03 — CLEAN BIT FLIP / WRONG CHECKSUM

	wrong := RAW(frame)
	wrong[6] ^= 0x01

	f := RECEIVE(TRANSMIT(wrong, 4), 4)

	ASSERT(f.Status == F, "CHECKSUM")

	fmt.Println(
		"03 BIT FLIP:",
		f.Status,
		f.Frame.Why,
	)

	// 04 — CUT SHORT

	short := RECEIVE(
		TRANSMIT(frame[:len(frame)-3], 4),
		4,
	)

	ASSERT(short.Status == U, "CUT_SHORT")

	fmt.Println(
		"04 CUT SHORT:",
		short.Status,
		short.Frame.Why,
	)

	// 05 — NOT2

	fmt.Print("05 NOT2:")

	for _, truth := range []Truth2{
		TruthT,
		TruthF,
		TruthU,
		TruthR,
	} {
		fmt.Printf(
			" %s->%s",
			truth,
			NOT2(truth),
		)
	}

	fmt.Println()

	// 06 — ALL 256 BYTE VALUES
	// INDENT 2 / 4 / 8

	count := 0

	for _, indent := range []Indent{2, 4, 8} {
		for n := 0; n < 256; n++ {
			line := BYTE_TO_LINE(byte(n), indent)

			decoded := LINE_TO_BYTE(
				line[:len(line)-1],
				indent,
			)

			ASSERT(decoded.Status == T, "BYTE_STATUS")
			ASSERT(*decoded.Value == byte(n), "BYTE_VALUE")

			count++
		}
	}

	fmt.Println("06 BYTE ROUNDTRIP:", count)

	// 07 — ALL TRANSMISSION CODES

	for _, row := range MATRIX {
		code, err := ENCODE(row.Encoding)

		ASSERT(err == nil, "ENCODE")
		ASSERT(code == row.Code, "CODE")

		decoded := DECODE(code)

		ASSERT(decoded.Status == T, "DECODE")
		ASSERT(*decoded.Encoding == row.Encoding, "ENCODING")

		fmt.Printf(
			"07 CODE=%02X BIN=%s INDENT=%d MODE=%s WRAP=%s\n",
			code,
			BIN4(code),
			row.Indent,
			row.Mode,
			row.Wrap,
		)
	}

	// 08 — RESERVED

	for _, code := range RESERVED {
		decoded := DECODE(code)

		ASSERT(decoded.Status == U, "RESERVED")
		ASSERT(decoded.Reserved, "RESERVED_FLAG")

		fmt.Printf(
			"08 RESERVED=%02X STATUS=%s\n",
			code,
			decoded.Status,
		)
	}

	// 09 — ALL EXIT CODES

	for n := int64(0); n <= 256; n++ {
		code := EXIT_CODE(n)

		ASSERT(code == uint8(n%256), "EXIT_CODE")
	}

	fmt.Println("09 EXIT_CODE: 0..255; 256=0")

	// 0A — EXIT / STATUS BIT 15

	for _, k := range []Bit{0, 1} {
		result, err := EXIT(k, 0x1234, 255)

		ASSERT(err == nil, "EXIT")
		ASSERT(result.ExitAfter == 1-k, "EXIT_COMPLEMENT")
		ASSERT(MSB16(result.Status) == k, "STATUS_MSB")
		ASSERT(result.Status&0x7FFF == 0x1234, "STATUS_LOW15")

		PRINT_JSON(result)
	}

	// 0B — BASE15 / BASE85

	ASSERT(len(BASE15) == 15, "BASE15")
	ASSERT(len(BASE85) == 85, "BASE85")

	for n := uint64(0); n <= 65535; n++ {
		b15 := ENCODE15(n)
		b85 := ENCODE85(n)

		d15, e15 := DECODE15(b15)
		d85, e85 := DECODE85(b85)

		ASSERT(e15 == nil, "DECODE15")
		ASSERT(e85 == nil, "DECODE85")

		ASSERT(d15.Uint64() == n, "BASE15_ROUNDTRIP")
		ASSERT(d85.Uint64() == n, "BASE85_ROUNDTRIP")
	}

	fmt.Println("0B BASE15/BASE85: 65536 values")

	// 0C — TRANSMISSION TOGGLES

	initial := Encoding{
		Indent: 2,
		Mode:   ModeSpace,
		Wrap:   NoWrap,
	}

	a := TOGGLE_ENCODING(initial, TOGGLE_MODE, true)
	b := TOGGLE_ENCODING(a.StateAfter, TOGGLE_WRAP, true)
	c := TOGGLE_ENCODING(b.StateAfter, NEXT_INDENT, true)

	ASSERT(c.StateAfter.Indent == 4, "INDENT")
	ASSERT(c.StateAfter.Mode == ModeTab, "MODE")
	ASSERT(c.StateAfter.Wrap == SoftWrap, "WRAP")

	fmt.Println(
		"0C TOGGLE:",
		HEX(byte(*c.Code)),
		c.StateAfter,
	)

	// 0D — FULL FRAME / ALL INDENT WIDTHS

	for _, indent := range []Indent{2, 4, 8} {
		encoded, err := ENCODE_TRANSMISSION(
			3,
			TruthT,
			body,
			Encoding{
				Indent: indent,
				Mode:   ModeTab,
				Wrap:   SoftWrap,
			},
		)

		ASSERT(err == nil, "TRANSMISSION")

		received := DECODE_TRANSMISSION(encoded)

		ASSERT(received.Status == T, "RECEIVE")
		ASSERT(bytes.Equal(received.Frame.Body, body), "SRC")

		fmt.Printf(
			"0D INDENT=%d CODE=%02X BYTES=%d STATUS=%s\n",
			indent,
			encoded.Code,
			encoded.ByteLength,
			received.Status,
		)
	}

	// 0E — REPEATED TOGGLE EVENT

	register := NEW_EVENT_REGISTER()

	first := register.APPLY(
		"TOGGLE/001",
		State0,
		FLIP,
		true,
	)

	repeated := register.APPLY(
		"TOGGLE/001",
		State1,
		FLIP,
		true,
	)

	ASSERT(first.StateAfter == State1, "FLIP")
	ASSERT(repeated == first, "DEDUPLICATION")

	fmt.Println("0E REPEATED EVENT:", repeated.StateAfter)

	// 0F — RAW HISTORY

	var history HistoryRegister

	index := history.APPEND(
		"BLOB",
		"local/self-test",
		wire,
	)

	record := history.GET(index)

	ASSERT(record.Status == T, "HISTORY")
	ASSERT(bytes.Equal(record.Value.Raw, wire), "HISTORY_RAW")

	fmt.Println("0F HISTORY:", record.Status)

	// RETURN

	PRINT_JSON(map[string]any{
		"STATUS":          T,
		"SELECT":          "T",
		"FRAME_HEX":       HEX_BYTES(frame),
		"FRAME_BYTES":     BYTE_ARRAY(frame),
		"INDENT":          4,
		"WIRE_BYTE_COUNT": len(wire),
		"TRUTH":           header.Truth,
		"ID6":             header.ID6,
		"BASE15":         ENCODE15(uint64(len(wire))),
		"BASE85":         ENCODE85(uint64(len(wire))),
		"EXIT_CODE":       strconv.Itoa(int(EXIT_CODE(256))),
		"GIT_PUSH":        "NOT_EXECUTED",
	})
}

func main() {
	SELF_TEST()
}


