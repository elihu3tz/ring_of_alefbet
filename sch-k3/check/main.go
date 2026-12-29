// go build && ./schk3check   (in sch-k3/check)
// Checks SCH-K3.mos (MOSF/1 frames, md5, sha2; carried by SCH-K3-MOS-FET.qasm) and the REST answers of sch_k3.py.
// returned: 0 every check holds, 125 a check breaks, 2 nothing decided (handshake/chnk-handshake.mlc, fromExit in sch_k3.py); other = 255-returned.
package main

import (
	"archive/zip"
	"bytes"
	"crypto/md5"
	"crypto/sha256"
	"encoding/base64"
	"encoding/binary"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"net/http"
	"os"
	"os/exec"
	"strings"
	"time"
)

const base = "http://127.0.0.1:8080"
const wantFrames = 34 // owner's line: CHNK|mos|SCH-K3.mos|frames=34

type tc struct{ body, want string }

// The 16 requests and answers of the owner's sch_k3.py list.
var all = []tc{
	{`{"op":"spectral8","count":[1,44]}`, "spectral8|RESULT|T|encoding=2"},
	{`{"op":"spectral8","count":[1,43]}`, "spectral8|RESULT|F|encoding=1"},
	{`{"op":"spectral","got":300}`, "spectral|RESULT|T|encoding=2"},
	{`{"op":"knot","a":"U"}`, "knot|RESULT|U|encoding=0"},
	{`{"op":"kand","a":"T","b":"U"}`, "kand|RESULT|U|encoding=0"},
	{`{"op":"knand","a":"F","b":"U"}`, "knand|RESULT|T|encoding=2"},
	{`{"op":"not8","a":0}`, "not8|RESULT|T|uint8=255"},
	{`{"op":"nand8","a":255,"b":255}`, "nand8|RESULT|T|uint8=0"},
	{`{"op":"fromExit","status":0}`, "fromExit|RESULT|T|encoding=2"},
	{`{"op":"fromExit","status":125}`, "fromExit|RESULT|F|encoding=1"},
	{`{"op":"fromExit","status":1}`, "fromExit|RESULT|U|encoding=0"},
	{`{"op":"matchBytes","said":300,"got":300}`, "matchBytes|RESULT|T|encoding=2"},
	{`{"op":"matchBytes","said":300,"got":299}`, "matchBytes|RESULT|F|encoding=1"},
	{`{"op":"single","frame":[99,104,110,107,47,49,0]}`, "single|RESULT|T|encoding=2"},
	{`{"op":"lc","c":65}`, "lc|RESULT|T|uint8=97"},
	{`{"op":"LC","c":97}`, "LC|RESULT|T|uint8=65"},
}

var nF, nU int

func k3(ok bool) string {
	if ok {
		return "T"
	}
	nF++
	return "F"
}

func say(p ...any) {
	s := make([]string, len(p))
	for i, x := range p {
		s[i] = fmt.Sprint(x)
	}
	fmt.Println("CHNK|" + strings.Join(s, "|"))
}

func unknown(p ...any) { nU++; say(append(p, "U")...) }

func hash(b []byte) string { return fmt.Sprintf("%x", sha256.Sum256(b)) }

// serve runs a python service, sends the requests and compares every answer.
func serve(label, py string, tests []tc) {
	cmd := exec.Command("python3", "-I", py, "--serve")
	if err := cmd.Start(); err != nil {
		unknown(label, "start", err)
		return
	}
	defer func() { cmd.Process.Kill(); cmd.Wait() }()
	c := &http.Client{Timeout: 5 * time.Second}
	var r *http.Response
	var err error
	for i := 0; i < 50; i++ {
		if r, err = c.Get(base + "/v1/spec"); err == nil {
			break
		}
		time.Sleep(100 * time.Millisecond)
	}
	if err != nil {
		unknown(label, "GET", "/v1/spec", "no answer")
		return
	}
	var spec struct {
		V int `json:"spectral_value"`
	}
	json.NewDecoder(r.Body).Decode(&spec)
	r.Body.Close()
	say(label, "GET", "/v1/spec", "", fmt.Sprintf("http=%d", r.StatusCode), fmt.Sprintf("spectral_value=%d", spec.V), "expected="+k3(r.StatusCode == 200 && spec.V == 300))
	h200, bad := 0, 0
	for _, t := range tests {
		r, err := c.Post(base+"/v1/evaluate", "application/json", strings.NewReader(t.body))
		if err != nil {
			unknown(label, "POST", t.body, err)
			bad++
			continue
		}
		var o struct {
			Chnk string `json:"chnk"`
		}
		json.NewDecoder(r.Body).Decode(&o)
		r.Body.Close()
		if r.StatusCode == 200 {
			h200++
		}
		ok := r.StatusCode == 200 && o.Chnk == "CHNK|guard|REST|"+t.want
		if !ok {
			bad++
		}
		say(label, "POST", "/v1/evaluate", t.body, fmt.Sprintf("http=%d", r.StatusCode), o.Chnk, "expected="+k3(ok))
	}
	say("sum", label, fmt.Sprintf("POST=%d", len(tests)), fmt.Sprintf("http_200=%d", h200), fmt.Sprintf("unexpected=%d", bad))
}

// mos reads SCH-K3.mos out of the qasm that carries it (SCH-B64 lines -> SCH-K3-MOS-FET.pyz.pyq -> SCH-K3.mos).
// MOSF/1: "MOSF\x01" | u16 width | u32 count | sha256 of the PYQ | MOS u16 length data, joined by FET.
// The frames joined are the PYQ: "PYQC\x01" | u64 length | sha1 | sha256 | payload, equal to sch_k3_cache.cpython-312.pyc.
// Every pair is md5 and sha2, read from the end to the start as assert.
func mos(qasm, pyq, cache string) {
	die := func(err any) { unknown("mos", "SCH-K3.mos", err) }
	src, err := os.ReadFile(qasm)
	if err != nil {
		die(err)
		return
	}
	var b64 strings.Builder
	for _, l := range strings.Split(string(src), "\n") {
		if x, ok := strings.CutPrefix(l, "// SCH-B64 "); ok {
			b64.WriteString(strings.TrimSpace(x))
		}
	}
	z, err := base64.StdEncoding.DecodeString(b64.String())
	if err != nil {
		die(err)
		return
	}
	f, err := member(z, "SCH-K3.mos")
	if err != nil {
		die(err)
		return
	}
	say("mos", "SCH-K3.mos", fmt.Sprintf("bytes=%d", len(f)), fmt.Sprintf("md5=%x", md5.Sum(f)), "sha2="+hash(f))
	if len(f) < 43 || string(f[:5]) != "MOSF\x01" {
		say("mos", "SCH-K3.mos", "MOSF/1", k3(false))
		return
	}
	width, count := int(binary.BigEndian.Uint16(f[5:])), int(binary.BigEndian.Uint32(f[7:]))
	var q []byte
	n, p := 0, 43
	for p < len(f) {
		if n > 0 {
			if !bytes.HasPrefix(f[p:], []byte("FET")) {
				break
			}
			p += 3
		}
		if !bytes.HasPrefix(f[p:], []byte("MOS")) || p+5 > len(f) {
			break
		}
		l := int(binary.BigEndian.Uint16(f[p+3:]))
		if p += 5; l == 0 || l > width || p+l > len(f) {
			break
		}
		q, p, n = append(q, f[p:p+l]...), p+l, n+1
	}
	say("mos", "SCH-K3.mos", fmt.Sprintf("frames=%d", n), fmt.Sprintf("header=%d", count), fmt.Sprintf("expected=%d", wantFrames), k3(n == wantFrames && n == count && p == len(f)))
	if len(q) < 65 || string(q[:5]) != "PYQC\x01" {
		say("mos", "SCH-K3.mos", "PYQ/1", k3(false))
		return
	}
	pz, err := os.ReadFile(pyq)
	if err != nil {
		die(err)
		return
	}
	in, err := member(pz, "SCH-K3.pyq")
	if err != nil {
		die(err)
		return
	}
	pyc, err := os.ReadFile(cache)
	if err != nil {
		die(err)
		return
	}
	pair := func(what string, a, b []byte) [][3]string {
		return [][3]string{{what, "md5", fmt.Sprintf("%x==%x", md5.Sum(a), md5.Sum(b))}, {what, "sha2", hash(a) + "==" + hash(b)}}
	}
	rows := [][3]string{{"SCH-K3.mos header", "sha2", fmt.Sprintf("%x==%s", f[11:43], hash(q))}}
	rows = append(rows, pair("SCH-K3.pyq", in, q)...)
	rows = append(rows, pair("sch_k3_cache.cpython-312.pyc", pyc, q[65:])...)
	for _, r := range rows {
		say("feedback", r[0], r[1], r[2])
	}
	fmt.Println("--- assert, end to start")
	for i := len(rows) - 1; i >= 0; i-- {
		x, y, _ := strings.Cut(rows[i][2], "==")
		e := 0
		if x != y {
			e = 125
			nF++
		}
		say("assert", rows[i][0], rows[i][1], fmt.Sprintf("returned=%d", e), fmt.Sprintf("other=%d", 255-e))
	}
}

func member(z []byte, name string) ([]byte, error) {
	r, err := zip.NewReader(bytes.NewReader(z), int64(len(z)))
	if err != nil {
		return nil, err
	}
	f, err := r.Open(name)
	if err != nil {
		return nil, err
	}
	defer f.Close()
	return io.ReadAll(f)
}

func main() {
	py := flag.String("py", "../in/sch_k3.py", "service")
	qasm := flag.String("qasm", "../in/SCH-K3-MOS-FET.qasm", "carries SCH-K3.mos")
	pyq := flag.String("pyq", "../in/SCH-K3.pyz.pyq", "holds SCH-K3.pyq")
	cache := flag.String("cache", "../in/sch_k3_cache.cpython-312.pyc", "payload")
	flag.Parse()
	src, err := os.ReadFile(*py)
	if err != nil {
		unknown("sch_k3.py", err)
	} else {
		say("sch_k3.py", "sha256="+hash(src))
		serve("sch_k3.py", *py, all)
	}
	mos(*qasm, *pyq, *cache)
	exit := 0
	if nF > 0 {
		exit = 125
	} else if nU > 0 {
		exit = 2
	}
	say("sum", "all", fmt.Sprintf("F=%d", nF), fmt.Sprintf("U=%d", nU), fmt.Sprintf("returned=%d", exit), fmt.Sprintf("other=%d", 255-exit), fmt.Sprintf("exit=%d", exit))
	os.Exit(exit)
}
