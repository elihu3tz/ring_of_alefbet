/* gate.c: the side with the C core. c = 1 because this file is the core.
   stdin: lines "a b" (bits). d = CNOT(a,b); k = CNOT(c,d); n = NAND(a,b). prints "d k n". */
#include <stdio.h>
#ifndef C
#define C 1
#endif
static int cnot(int c,int t){return c?!t:t;}
static int nand(int a,int b){return !(a&&b);}
int main(void){int a,b,r;
  while((r=scanf("%d %d",&a,&b))==2){
    if((a|b)&~1) return 2;
    int d=cnot(a,b); printf("%d %d %d\n",d,cnot(C,d),nand(a,b)); }
  return r==EOF?0:2; }
