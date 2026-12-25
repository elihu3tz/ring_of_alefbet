#!/usr/bin/env python3
"""Local, pure-evaluation REST reference. No external calls or command execution."""
import json
import re
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, HTTPServer

MIN_BYTES = (0x01, 0x2C)
MIN = (MIN_BYTES[0] << 8) | MIN_BYTES[1]
K3 = {"U": 0, "F": 1, "T": 2}
NOT = {"T":"F","F":"T","U":"U"}
MAX_BODY = 65536

def integer(value, maximum=None):
    if type(value) is not int or value < 0 or (maximum is not None and value > maximum):
        raise ValueError("invalid unsigned integer")
    return value

def byte(value):
    return integer(value, 255)

def truth(value):
    return "T" if value else "F"

def state(value):
    if type(value) is not str or value not in K3:
        raise ValueError("invalid K3 state")
    return value

def kand(a,b):
    a,b = state(a),state(b)
    if "F" in (a,b): return "F"
    if a==b=="T": return "T"
    return "U"

def fields(req, *names):
    if set(req) != {"op", *names}:
        raise ValueError("invalid request fields")
    return [req[n] for n in names]

def evaluate(req):
    if not isinstance(req,dict) or type(req.get("op")) is not str:
        raise ValueError("missing op")
    op = req["op"]
    if op == "spectral8":
        c, = fields(req,"count")
        if not isinstance(c,list) or len(c)!=2: raise ValueError("expected two UINT8")
        hi,lo = map(byte,c)
        out=truth((hi,lo)>=MIN_BYTES)
    elif op == "spectral":
        x, = fields(req,"got"); out=truth(integer(x)>=MIN)
    elif op == "knot":
        a, = fields(req,"a"); out=NOT[state(a)]
    elif op in ("kand","knand"):
        a,b=fields(req,"a","b"); out=kand(a,b)
        if op=="knand": out=NOT[out]
    elif op == "not8":
        a, = fields(req,"a"); out=byte(a)^255
    elif op == "nand8":
        a,b=fields(req,"a","b"); out=(byte(a)&byte(b))^255
    elif op == "fromExit":
        status,=fields(req,"status"); out={0:"T",125:"F"}.get(byte(status),"U")
    elif op == "matchBytes":
        said, got=fields(req,"said","got"); out=truth(integer(said)==integer(got))
    elif op == "single":
        frame,=fields(req,"frame")
        if not isinstance(frame,list):raise ValueError("expected byte array")
        for x in frame: byte(x)
        out=truth(bool(frame) and frame[-1]==0)
    elif op in ("lc","LC"):
        c,=fields(req,"c"); c=byte(c)
        out=(c|32) if op=="lc" and 65<=c<=90 else (c&223) if op=="LC" and 97<=c<=122 else c
    else:
        raise ValueError("unknown operation")
    if type(out) is str:
        return {"op":op,"type":"K3","value":out,"encoding":K3[out],
                "chnk":f"CHNK|guard|REST|{op}|RESULT|{out}|encoding={K3[out]}"}
    return {"op":op,"type":"UINT8","value":out,
            "chnk":f"CHNK|guard|REST|{op}|RESULT|T|uint8={out}"}

class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body):
        data=json.dumps(body,ensure_ascii=True).encode()
        self.send_response(code)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path!="/v1/spec":
            return self.reply(404,{"error":"not found"})
        self.reply(200,{"format":"CHNK-REST/1","K3":K3,
                        "spectral_min":list(MIN_BYTES),"spectral_value":MIN,
                        "mode":"PURE_EVALUATION","authorization":"U",
                        "external_activation":False})

    def do_POST(self):
        if self.path!="/v1/evaluate":
            return self.reply(404,{"error":"not found"})
        try:
            if self.headers.get_content_type()!="application/json":
                return self.reply(415,{"error":"JSON required"})
            n=int(self.headers.get("Content-Length","-1"))
            if n<0 or n>MAX_BODY:
                return self.reply(413,{"error":"invalid body size"})
            data=self.rfile.read(n)
            if len(data)!=n: raise ValueError("incomplete request")
            result=evaluate(json.loads(data))
        except (ValueError,UnicodeError,TypeError):
            return self.reply(400,{"error":"invalid evaluation request"})
        self.reply(200,result)


# CNBF/1 grammar: source specification, not evaluated as Python.
# The supplied closing comment delimiter and statement alternatives are completed.
CNBF_GRAMMAR = r'''
(* SCH-K3.cnbf | CNBF/1 | EBNF | UINT8 | IDENT=8 | ROOT=EMPTY *)
program         = { statement } ;
statement       = declaration | assignment | expression | chnk | frame | wrapup ;
root            = "{" , "}" ;
declaration     = "#" , identifier , "=" , value ;
reference       = "@" , identifier ;
subject         = "$" , identifier ;
negation        = "NOT(" , expression , ")" ;
operator        = "$" | "#" | "@" | "/" | "." | "%" | "!" | "&" | "=" | "&&" | "==" ;
assignment      = target , "=" , expression ;
target          = subject , { selector } ;
selector        = property | path ;
property        = "." , identifier ;
path            = "/" , component ;
component       = identifier | reference | subject | "[" , identifier , "]" ;
expression      = conjunction ;
conjunction     = comparison , { "&&" , comparison } ;
comparison      = binding , [ "==" , binding ] ;
binding         = normalized , { "&" , normalized } ;
normalized      = unary , { "%" , unary } ;
unary           = [ "!" ] , primary ;
primary         = target | reference , { selector } | negation
                | spectral | "%" , "(" , expression , ")" | "(" , expression , ")" | value ;
k3              = "T" | "F" | "U" ;
boolean         = "true" | "false" | "not(true)" ;
value           = k3 | boolean | number | string | root | array ;
array           = "[" , [ value , { "," , value } ] , "]" ;
chnk            = "CHNK" , "|" , identifier , "|" , identifier , "|"
                , identifier , "|" , identifier , "|" , k3 , "|" , payload ;
spectral        = "%" , "(" , quantity , "/" , threshold , ")" ;
quantity        = number , unit ;
threshold       = "300" , "B" | "0.3" , "KB" | "0.29296875" , "KiB" ;
unit            = "B" | "KB" | "KiB" ;
frame           = ".FRAME" , identifier , { statement } , ".END" ;
format          = "YML" | "YAML" | "YMLC" | "MLC" | "XMLC" | "TTF" | "CNBF" | "CHNK" ;
wrapup          = ".WrapUp" , "#FORMAT" , "=" , format , "@ROOT" , "=" , root
                , "$LIVE" , "=" , k3 , ".END" ;
identifier      = letter , { letter | digit | "_" | "-" } ;
number          = integer , [ "." , integer ] ;
integer         = digit , { digit } ;
string          = '"' , { character - '"' } , '"' ;
payload         = { character - newline } ;
letter          = "A" | "B" | "C" | "D" | "E" | "F" | "G" | "H" | "I" | "J"
                | "K" | "L" | "M" | "N" | "O" | "P" | "Q" | "R" | "S" | "T"
                | "U" | "V" | "W" | "X" | "Y" | "Z"
                | "a" | "b" | "c" | "d" | "e" | "f" | "g" | "h" | "i" | "j"
                | "k" | "l" | "m" | "n" | "o" | "p" | "q" | "r" | "s" | "t"
                | "u" | "v" | "w" | "x" | "y" | "z" ;
digit           = "0" | "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9" ;
character       = ? Unicode scalar value ? ;
newline         = ? U+000A or U+000D ? ;
'''

SEMANTICS = {
    "$":"SUBJECT", "#":"DECLARATION", "@":"REFERENCE", "/":"PATH",
    ".":"PROPERTY", "%":"NORMALIZATION", "!":"KNOT", "&":"BIND",
    "=":"ASSIGNMENT", "&&":"KAND", "==":"EQUALITY",
    "ABSENT(!)":"IDENTITY", "ABSENT(%)":"NO_NORMALIZATION", "UNBOUND($)":"U",
    "ROOT":{}, "THRESHOLD_BYTES":300, "KB":1000, "KiB":1024,
    "YMLC_HEAD_BYTES":45, "LEXER":"LONGEST_MATCH",
    "EXECUTION":"NOT_RUN", "ACTIVATION":"F",
}
IDENT=8
ROOT={}
SPECTRAL_MIN=MIN_BYTES
CNBF_PARSER_SCOPE="CHNK_RECORDS_NAND_SPECTRAL_ONLY"

_ID=r"[A-Za-z][A-Za-z0-9_-]*"
_CHNK=re.compile(r"\ACHNK\|("+_ID+r")\|("+_ID+r")\|("+_ID+r")\|("+_ID+r")\|([TFU])\|([^\r\n]*)\Z")
def parse_chnk(line):
    m=_CHNK.fullmatch(line)
    if not m: raise ValueError("invalid CNBF CHNK record")
    return dict(zip(("agent","scope","operation","target","state","payload"),m.groups()))

_Q=r"([0-9]+(?:\.[0-9]+)?)\s*(KiB|KB|B)"
_SPECTRAL=re.compile(r"\A%\(\s*"+_Q+r"\s*/\s*"+_Q+r"\s*\)\Z")
def quantity_bytes(number,unit):
    return Decimal(number)*{"B":1,"KB":1000,"KiB":1024}[unit]

def spectral_expression(expression):
    m=_SPECTRAL.fullmatch(expression)
    if not m: raise ValueError("invalid spectral expression")
    a,au,b,bu=m.groups()
    if quantity_bytes(b,bu)!=Decimal(300):
        raise ValueError("threshold must equal 300 B")
    return truth(quantity_bytes(a,au)>=Decimal(300))

REST_REQUESTS = '# SCH-K3 / CHNK REST v1 — request collection; no automatic execution.\n# Local reference server: python3 chnk_rest.py\n# HTTP 200 = successful evaluation, not necessarily K3.T.\n@base = http://127.0.0.1:8080\n\n### CONST / SPEC\nGET {{base}}/v1/spec\n\n### SPECTRAL8: 0x012C = 300 -> T\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"spectral8","count":[1,44]}\n\n### SPECTRAL8: 0x012B = 299 -> F\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"spectral8","count":[1,43]}\n\n### SPECTRAL unrestricted -> T\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"spectral","got":300}\n\n### K3 NOT -> U\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"knot","a":"U"}\n\n### K3 NAND -> U\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"kand","a":"T","b":"U"}\n\n### K3 NAND -> T\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"knand","a":"F","b":"U"}\n\n### UINT8 NOT -> 255\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"not8","a":0}\n\n### UINT8 NAND -> 0\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"nand8","a":255,"b":255}\n\n### EXIT -> T\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"fromExit","status":0}\n\n### EXIT -> F\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"fromExit","status":125}\n\n### EXIT -> U\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"fromExit","status":1}\n\n### MATCH BYTES / count only -> T\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"matchBytes","said":300,"got":300}\n\n### MATCH BYTES / count only -> F\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"matchBytes","said":300,"got":299}\n\n### SINGLE / explicit terminal sentinel -> T\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"single","frame":[99,104,110,107,47,49,0]}\n\n### ASCII lower -> 97\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"lc","c":65}\n\n### ASCII upper -> 65\nPOST {{base}}/v1/evaluate\nContent-Type: application/json\n\n{"op":"LC","c":97}\n'

def main():
    # Explicit command only; default prints metadata rather than launching HTTP.
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--serve",action="store_true")
    parser.add_argument("--evaluate",metavar="JSON")
    parser.add_argument("--spectral",metavar="CNBF_EXPRESSION")
    args=parser.parse_args()
    if sum((args.serve,args.evaluate is not None,args.spectral is not None))>1:
        parser.error("select one operation")
    if args.serve:
        HTTPServer(("127.0.0.1",8080),Handler).serve_forever()
    elif args.evaluate is not None:
        print(json.dumps(evaluate(json.loads(args.evaluate))))
    elif args.spectral is not None:
        print(spectral_expression(args.spectral))
    else:
        print(json.dumps({"format":"CNBF/1","ident":IDENT,"root":ROOT,
            "threshold":300,"execution":"NOT_RUN","activation":"F",
            "parser_scope":CNBF_PARSER_SCOPE}))

if __name__ == "__main__":
    main()
