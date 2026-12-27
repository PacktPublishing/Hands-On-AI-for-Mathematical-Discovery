/* The first version of check.h, with a bug that CBMC finds. */
#include <stdbool.h>
#include <stdint.h>

enum { MAXN = 32 };

/* Match every vertex with its parent if both are free, from the
   last vertex to the first. The array child[] receives the matched
   children. */
static int matched(int n, const int p[], int child[]) {
  int size = 0;
  int used = 0;
  for (int v = n - 1; v > 0; v--) {
    int edge = 1 << v | 1 << p[v];
    if ((used & edge) == 0) {
      used |= edge;
      child[size++] = v;
    }
  }
  return size;
}

static int degree(int n, const int p[], int c) {
  int d = c > 0;
  for (int v = c + 1; v < n; v++)
    d += p[v] == c;
  return d;
}

/* sqrt(N) <= sqrt(D) + k, in whole numbers */
static bool good(int N, int D, int k) {
  int e = N - D - k * k;
  return e <= 0 || e * e <= 4 * k * k * D;
}

static bool check(int n, const int p[]) {
  int child[MAXN];
  int k = matched(n, p, child) - 1;
  for (int c = 0; c < n; c++)
    if (good(n - 1, degree(n, p, c), k))
      return true;
  return false;
}
