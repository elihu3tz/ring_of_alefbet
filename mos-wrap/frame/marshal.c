/* SPDX-License-Identifier: Apache-2.0  namespace @elihu3tz  envelope MOS1 */
#include <stdio.h>
#include <string.h>

#define G "\033[32m"   /* match    */
#define R "\033[31m"   /* mismatch */
#define Y "\033[33m"   /* header   */
#define C "\033[36m"   /* CHNK     */
#define Z "\033[0m"

typedef struct { const char *name, *md5_in, *md5_fb, *sha_in, *sha_fb; long bytes; } Member;

static const Member feedback[] = {   /* 3 -> 2 -> 1 */
 {"[3] ElsRuntimeBridge.mos",
  "b6735ff21a6c53b2ed4eb1a3113cdcee","b6735ff21a6c53b2ed4eb1a3113cdcee",
  "1d0ff8e9879b3b0657707cb3f6d624f0e1f7004fdf996790f52eece48ae10ee5",
  "1d0ff8e9879b3b0657707cb3f6d624f0e1f7004fdf996790f52eece48ae10ee5",2858},
 {"[2] els-elihu3tz.mos.fet",
  "5d44919525afa9c400e91d216501eb2a","5d44919525afa9c400e91d216501eb2a",
  "47423bef37c44000b43f477c04b0b31f51d76e02cced81363651f75b1c77cfda",
  "47423bef37c44000b43f477c04b0b31f51d76e02cced81363651f75b1c77cfda",9881},
 {"[1] mos.fet.mos",
  "f61177e9a390d03fed8d9462f009eccd","f61177e9a390d03fed8d9462f009eccd",
  "e2e34a3bdde2056478b304d44ed0cb307fec162b636e9e40bb85e6148b8780e8",
  "e2e34a3bdde2056478b304d44ed0cb307fec162b636e9e40bb85e6148b8780e8",9460},
};
static const Member cycle = {"cycle 3->2->1",
  "d5ba8975bd39bd803379565ec292873b","d5ba8975bd39bd803379565ec292873b",
  "526e14a5427c433a8105588d6c200eb18e903599713228695616f1b3cf416f09",
  "526e14a5427c433a8105588d6c200eb18e903599713228695616f1b3cf416f09",22199};

static int decide(const char *label, const char *a, const char *b) {
  int ok = strcmp(a, b) == 0;
  printf("%-16s %s%s%s\n%-16s %s%s%s\n", label, ok?G:R, a, Z, "", ok?G:R, b, Z);
  return ok;
}

static int member(const Member *m) {
  int ok = 1;
  printf(Y "%s" Z "\n", m->name);
  ok &= decide("MD5.in/fb", m->md5_in, m->md5_fb);
  ok &= decide("SHA256.in/fb", m->sha_in, m->sha_fb);
  printf("assert = %s%s%s\n", ok?G:R, ok?"==":"!=", Z);
  return ok;
}

int main(void) {
  int all = 1; long sum = 0;
  printf(C "CHNK|namespace|@elihu3tz\nCHNK|envelope|MOS1\n"
           "CHNK|forward|1->2->3\nCHNK|feedback|3->2->1" Z "\n\n");
  printf(Y "ASSERT 3 -> 2 -> 1" Z "\n");
  for (size_t i = 0; i < sizeof feedback / sizeof *feedback; i++) {
    all &= member(&feedback[i]); sum += feedback[i].bytes;
  }
  printf("\n" Y "ASSERT cycle" Z "\n");
  int bytes = sum == cycle.bytes;
  printf("%-16s %s%ld == %ld%s\n", "Bytes.in/fb", bytes?G:R, sum, cycle.bytes, Z);
  all &= bytes & member(&cycle);
  printf("\n" Y "GitBlob" Z "\n"
         "members  3\nbytes    22323\nGitSHA1  005387b4ab0d39abd2fc6b56ab61d61ddceeec96\n"
         "MD5      2446da999001bcea67affc754f52ebe1\n"
         "SHA256   c15a089ee04b9e11ac89fb0bb8eca9581617eb2146b3fdae2c92266f559ea05e\n\n");
  printf(C "CHNK|assert|MD5|%s\nCHNK|assert|SHA2|%s\nCHNK|assert|feedback_cycle|%s" Z "\n",
         all?"==":"!=", all?"==":"!=", all?"==":"!=");
  return all ? 0 : 125;
}
