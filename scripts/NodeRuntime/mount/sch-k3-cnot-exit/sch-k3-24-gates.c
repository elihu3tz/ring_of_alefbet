/* SCH-K3 / SSEM / 24 NAND2 gates.
 * Exact Boolean topology from the last binary Esolang program:
 * n0..n9 = AND6 reduction, n10..n23 = 14 NOT stages
 * (each NOT uses one NAND2 with joined inputs).
 * Default i0..i5 = 111100; U maps to zero.
 * No external activation or host action is performed.
 * Build: cc -std=c11 -O2 -Wall -Wextra -Werror sch-k3-24-gates.c -o sch-k3-24
 * Run: ./sch-k3-24 [six-bit-input | --self-test]
 */
#include <stdio.h>
#include <string.h>
#include <stdbool.h>

enum { INPUTS=6, GATES=24 };
static const unsigned char wire[GATES][2] = {
    { 0,  1}, /* n0: NAND(i0,i1) */
    { 6,  6}, /* n1: NAND(n0,n0) */
    { 7,  2}, /* n2: NAND(n1,i2) */
    { 8,  8}, /* n3: NAND(n2,n2) */
    { 9,  3}, /* n4: NAND(n3,i3) */
    {10, 10}, /* n5: NAND(n4,n4) */
    {11,  4}, /* n6: NAND(n5,i4) */
    {12, 12}, /* n7: NAND(n6,n6) */
    {13,  5}, /* n8: NAND(n7,i5) */
    {14, 14}, /* n9: NAND(n8,n8) */
    {15, 15}, /* n10: NAND(n9,n9) */
    {16, 16}, /* n11: NAND(n10,n10) */
    {17, 17}, /* n12: NAND(n11,n11) */
    {18, 18}, /* n13: NAND(n12,n12) */
    {19, 19}, /* n14: NAND(n13,n13) */
    {20, 20}, /* n15: NAND(n14,n14) */
    {21, 21}, /* n16: NAND(n15,n15) */
    {22, 22}, /* n17: NAND(n16,n16) */
    {23, 23}, /* n18: NAND(n17,n17) */
    {24, 24}, /* n19: NAND(n18,n18) */
    {25, 25}, /* n20: NAND(n19,n19) */
    {26, 26}, /* n21: NAND(n20,n20) */
    {27, 27}, /* n22: NAND(n21,n21) */
    {28, 28}, /* n23: NAND(n22,n22) */
};
_Static_assert(sizeof wire / sizeof wire[0] == 24, "24 gates required");

static void run(const bool input[INPUTS], bool nodes[INPUTS+GATES]) {
    for (unsigned k=0;k<INPUTS;k++) nodes[k]=input[k];
    for (unsigned k=0;k<GATES;k++)
        nodes[INPUTS+k]=!(nodes[wire[k][0]] & nodes[wire[k][1]]);
}
static int self_test(void) {
    for (unsigned m=0;m<64;m++) {
        bool input[INPUTS], nodes[INPUTS+GATES];
        for (unsigned k=0;k<INPUTS;k++) input[k]=(m>>k)&1u;
        run(input,nodes);
        for (unsigned k=9;k<24;k++)
            if (nodes[INPUTS+k] != ((m==63) ^ ((k-9)&1u))) {
                fprintf(stderr,"FAIL vector=%u gate=%u\n",m,k);
                return 1;
            }
    }
    puts("PASS: 64/64 vectors; 15 outputs per vector; 960 comparisons.");
    return 0;
}
int main(int argc,char **argv) {
    const char *s="111100";
    if(argc==2 && !strcmp(argv[1],"--self-test")) return self_test();
    if(argc==2) s=argv[1];
    if(argc>2 || strlen(s)!=INPUTS || strspn(s,"01")!=INPUTS) {
        fprintf(stderr,"Usage: %s [six-bit-input | --self-test]\n",argv[0]);
        return 2;
    }
    bool input[INPUTS], nodes[INPUTS+GATES];
    for(unsigned k=0;k<INPUTS;k++) input[k]=(s[k]=='1');
    run(input,nodes);
    printf("INPUT=%s\nGATES=%d\n",s,GATES);
    for(unsigned k=0;k<GATES;k++) printf("n%u=%d\n",k,nodes[INPUTS+k]);
    printf("ROOT=%d NOT_ROOT=%d ACTIVATION=%d\n",
           nodes[INPUTS+9],nodes[INPUTS+10],nodes[INPUTS+11]);
    printf("ADDITIONAL_NOT12=");
    for(unsigned k=12;k<24;k++) printf("%d",nodes[INPUTS+k]);
    printf("\nFULL_OUTPUT=");
    for(unsigned k=9;k<24;k++) printf("%d",nodes[INPUTS+k]);
    putchar('\n');
    return 0;
}
