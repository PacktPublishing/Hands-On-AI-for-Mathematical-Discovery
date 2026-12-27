/* What CBMC has to prove, for every list of parents. */
#include <assert.h>
#ifdef FIRST
#include "check_first.h"
#else
#include "check.h"
#endif

#ifndef LIMIT
#define LIMIT MAXN
#endif

int nondet_int(void);

int main(void) {
  int n = nondet_int();
  __CPROVER_assume(2 <= n && n <= LIMIT);
  int p[MAXN];
  for (int v = 1; v < n; v++)
    __CPROVER_assume(0 <= p[v] && p[v] < v);

#ifdef DISJOINT /* the matched edges share no vertex */
  int child[MAXN];
  int m = matched(n, p, child);
  int i = nondet_int(), j = nondet_int();
  __CPROVER_assume(0 <= i && i < j && j < m);
  int v = child[i], w = child[j];
  assert(v != w && v != p[w] && p[v] != w && p[v] != p[w]);
#else /* no overflow, no access outside an array */
  check(n, p);
#endif
}
