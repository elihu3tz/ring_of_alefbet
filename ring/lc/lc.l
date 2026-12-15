%{
#include <stdio.h>
#include <string.h>
static char seen[256]; static int ns = 0;
static char want[256] = "";
static int line = 1;
%}
%option noyywrap
WS   [ \t]+
%%
^"#lc"{WS}[0-9]+      { const char *p = yytext + 3; p += strspn(p, " \t");
                        printf("%d\tVERSION\t%s\n", line, p); }
^"@"[a-z]+{WS}.*      { printf("%d\tMETA\t%s\n", line, yytext + 1); }
^[a-z]+{WS}[TFU]{WS}[osnraxz]{WS}"|"{WS}.* {
                        char verb[32], k, s;
                        const char *text = strchr(yytext, '|') + 1;
                        text += strspn(text, " \t");
                        sscanf(yytext, "%31s %c %c", verb, &k, &s);
                        if (ns < 255) seen[ns++] = k;
                        printf("%d\tTRIGGER\t%s\t%c\t%c\t%s\n", line, verb, k, s, text); }
^"=echo"{WS}[TFU]+    { const char *p = yytext + 5; p += strspn(p, " \t");
                        strncpy(want, p, 255);
                        printf("%d\tSUMMARY\techo\t%s\n", line, p); }
^"="[a-z]+{WS}.*      { printf("%d\tSUMMARY\t%s\n", line, yytext + 1); }
^.+                   { printf("%d\tU\t%s\n", line, yytext); }
\n                    { line++; }
%%
int main(void) {
    yylex();
    seen[ns] = '\0';
    printf("echo\t%s\t%s\n", strcmp(seen, want) == 0 ? "T" : "U", seen);
    return 0;
}
