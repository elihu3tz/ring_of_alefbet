// go run . -py ../in/sch_k3.py -mos ../in/SCH-K3.mos
// Checks SCH-K3.mos (MOS1 frames, sha1, sha256) and the REST answers of sch_k3.py.
// Exit: 0 all T, 1 any F, 2 no F and at least one U.
package main

import (
	"bufio"
	"bytes"
	"compress/zlib"
	"crypto/sha1"
	"crypto/sha256"
	"encoding/binary"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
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

// mos reads MOS1: "MOS1" | u8 names length | names joined by "|" | sha1 of entry 1 | u32 BE length of entry 1 | zlib streams.
func mos(path, pySha string) {
	label := filepath.Base(path)
	b, err := os.ReadFile(path)
	if errors.Is(err, os.ErrNotExist) {
		unknown("mos", label, "file not in this tree")
		return
	}
	if err != nil {
		unknown("mos", label, err)
		return
	}
	say("mos", label, fmt.Sprintf("bytes=%d", len(b)), "sha256="+hash(b))
	if len(b) < 5 || string(b[:4]) != "MOS1" || len(b) < 29+int(b[4]) {
		say("mos", label, "MOS1", k3(false))
		return
	}
	n := int(b[4])
	names := strings.Split(string(b[5:5+n]), "|")
	want, size := b[5+n:25+n], binary.BigEndian.Uint32(b[25+n:29+n])
	rd := bufio.NewReader(bytes.NewReader(b[29+n:]))
	var frames [][]byte
	for {
		if _, err := rd.Peek(1); err == io.EOF {
			break
		}
		z, err := zlib.NewReader(rd)
		var raw []byte
		if err == nil {
			raw, err = io.ReadAll(z)
		}
		if err != nil {
			say("mos", label, fmt.Sprintf("frame=%d", len(frames)+1), err, k3(false))
			break
		}
		frames = append(frames, raw)
	}
	say("mos", label, fmt.Sprintf("names=%d", len(names)), fmt.Sprintf("frames=%d", len(frames)), fmt.Sprintf("expected=%d", wantFrames), k3(len(frames) == wantFrames))
	if len(frames) == 0 {
		return
	}
	got := sha1.Sum(frames[0])
	say("mos", label, "entry 1", fmt.Sprintf("sha1=%x", got), fmt.Sprintf("bytes=%d", len(frames[0])), k3(bytes.Equal(want, got[:]) && int(size) == len(frames[0])))
	for i, f := range frames {
		if j := bytes.IndexByte(f, 0); bytes.HasPrefix(f, []byte("blob ")) && j > 0 {
			f = f[j+1:]
		}
		if hash(f) != pySha {
			continue
		}
		dir, err := os.MkdirTemp("", "mos")
		if err == nil {
			defer os.RemoveAll(dir)
			p := filepath.Join(dir, "sch_k3.py")
			if err = os.WriteFile(p, f, 0o600); err == nil {
				say("mos", label, fmt.Sprintf("frame=%d", i+1), "same sha256 as sch_k3.py", "T")
				serve(label, p, []tc{all[0], all[3], all[7], all[11]})
				return
			}
		}
	}
	unknown("mos", label, "REST", "no frame has the sha256 of sch_k3.py")
}

func main() {
	py := flag.String("py", "../in/sch_k3.py", "service")
	m := flag.String("mos", "../in/SCH-K3.mos", "MOS1 file")
	flag.Parse()
	src, err := os.ReadFile(*py)
	if err != nil {
		unknown("sch_k3.py", err)
	} else {
		say("sch_k3.py", "sha256="+hash(src))
		serve("sch_k3.py", *py, all)
	}
	mos(*m, hash(src))
	exit := 0
	if nF > 0 {
		exit = 1
	} else if nU > 0 {
		exit = 2
	}
	say("sum", "all", fmt.Sprintf("F=%d", nF), fmt.Sprintf("U=%d", nU), fmt.Sprintf("exit=%d", exit))
	os.Exit(exit)
}
