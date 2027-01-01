import re
d=open("out5/root","rb").read()
try: t=d.decode("utf-8"); u=True
except Exception: u=False; t=""
L=d.split(b"\n")
print("valid_utf8",u)
print("no_NUL",b"\0" not in d)
print("every_line_newline_terminated",d.endswith(b"\n"))
print("no_CR",b"\r" not in d)
print("no_BOM",not d.startswith(b"\xef\xbb\xbf"))
print("no_other_control_chars",not re.search(rb"[\x01-\x08\x0b-\x1f\x7f]",d))
print("lines_within_LINE_MAX",all(len(l)<2048 for l in L))
print("ascii_only_lines",[all(b<128 for b in l) for l in L[:-1]])
print("filename_portable",bool(re.fullmatch(r"[A-Za-z0-9._-]+","root")))
print("same_as_previous_export",d==open("out4/root","rb").read())
