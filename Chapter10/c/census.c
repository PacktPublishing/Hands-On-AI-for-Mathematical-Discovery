/* The walk of Chapter 6 through all trees on n vertices, with the
   check of check.h. Prints the trees that the check leaves open. */
#include <stdio.h>
#include <stdlib.h>
#include "check.h"

/* L[0..n-1] are the levels in preorder. Raise the tree at p. */
static bool raise(int n, int L[], int p) {
  if (p == 0)
    return false;
  int q = p - 1;
  while (L[q] != L[p] - 1)
    q--;
  for (int i = p; i < n; i++)
    L[i] = L[i - p + q];
  return true;
}

static int second_child(int n, const int L[]) {
  int m = 2;
  while (m < n && L[m] != 1)
    m++;
  return m;
}

static int height(const int L[], int from, int to) {
  int h = 0;
  for (int i = from; i < to; i++)
    if (L[i] > h)
      h = L[i];
  return h;
}

/* Is this rooted tree the representative of its free tree? */
static bool canonical(int n, const int L[]) {
  int m = second_child(n, L);
  int first = height(L, 1, m) - 1, rest = height(L, m, n);
  if (first != rest)
    return first < rest;
  if (m - 1 != n - m + 1)
    return m - 1 < n - m + 1;
  for (int i = 1; i < m - 1; i++)
    if (L[1 + i] - 1 != L[m + i - 1])
      return L[1 + i] - 1 < L[m + i - 1];
  return true;
}

static bool settle(int n, int L[]) {
  if (canonical(n, L))
    return true;
  int p = second_child(n, L) - 1, old = L[p];
  if (!raise(n, L, p))
    return false;
  if (old > 2) {
    int h = height(L, 1, second_child(n, L));
    for (int i = 0; i < h; i++)
      L[n - h + i] = i + 1;
  }
  return true;
}

int main(int argc, char *argv[]) {
  int n = argc > 1 ? atoi(argv[1]) : 18;
  if (n < 3 || n > MAXN)
    return 1;
  int L[MAXN], p[MAXN], last[MAXN];
  for (int i = 0; i < n; i++)
    L[i] = i <= n / 2 ? i : i - n / 2;
  long trees = 0, open = 0;
  for (bool more = settle(n, L); more;) {
    trees++;
    for (int i = 0; i < n; i++) {
      p[i] = i ? last[L[i] - 1] : 0;
      last[L[i]] = i;
    }
    if (!check(n, p)) {
      open++;
      printf("open:");
      for (int i = 1; i < n; i++)
        printf(" %d", L[i]);
      printf("\n");
    }
    int q = n - 1;
    while (L[q] == 1)
      q--;
    more = raise(n, L, q) && settle(n, L);
  }
  printf("n = %d: %ld trees, %ld open\n", n, trees, open);
}
