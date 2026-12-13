#!/usr/bin/env bash
# Worst-case cost of one prompt-lookup scan (paper Sec. "Overhead"): times the
# engine's own ngram_draft, cut verbatim from ae.patch, with no match anywhere,
# so both the 3-token and the 2-token scan run to the start of the history.
#   ./little_gemma/lookup_cost.sh      # on the board; 1 s, CPU only
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
{
  printf '#include <stdio.h>\n#include <string.h>\n#include <time.h>\n'
  sed -n '/^+static int ngram_draft/,/^+}/p' "$HERE/ae.patch" | sed 's/^+//'
  cat <<'EOF'
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+1e-9*t.tv_nsec;}
int main(void){
  int lens[]={2100,8192}; static int h[8192]; int d[8];
  for(int l=0;l<2;l++){
    int n=lens[l]; for(int i=0;i<n;i++) h[i]=i;   /* distinct ids: no match */
    volatile int sink=0; double t=now();
    for(int r=0;r<100000;r++) sink+=ngram_draft(h,n,d,2);
    printf("history %5d tokens, no match: %.1f us\n",n,1e6*(now()-t)/100000);
  }
  int m[]={1,2,3,4,5,9,1,2,3};                    /* self-check: a real match */
  if(ngram_draft(m,9,d,2)!=2||d[0]!=4||d[1]!=5){puts("SELF-CHECK FAILED");return 1;}
  return 0;
}
EOF
} > "$T/c.c"
gcc -O3 -o "$T/c" "$T/c.c" && "$T/c"     # -O3: the engine's Release flags
