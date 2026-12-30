/* The oracle: every free tree with n vertices and its nine
   invariants, written independently of the system it judges.
   Trees: all rooted trees by the successor rule of Beyer and
   Hedetniemi, kept if the root is the centre (for two centres,
   the rooting with the larger half). Invariants: greedy matching,
   independence by dynamic programming, greedy domination, the
   diameter from heights, Wiener's index from subtree sizes, and
   lambda_1 by bisection with the eigenvalue count of Jacobs and
   Trevisan.  Usage: oracle N > rows.bin  or  oracle - < tree */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXN 32
static int n, L[MAXN], par[MAXN];

static int next_rooted(void) {        /* Beyer-Hedetniemi */
  int p = n - 1, q, i;
  while (p > 0 && L[p] == 1) p--;
  if (p == 0) return 0;
  q = p - 1;
  while (L[q] != L[p] - 1) q--;
  for (i = p; i < n; i++) L[i] = L[i - p + q];
  return 1;
}

static void parents(void) {
  int last[MAXN], i;
  par[0] = -1; last[0] = 0;
  for (i = 1; i < n; i++) { par[i] = last[L[i] - 1]; last[L[i]] = i; }
}

/* canonical code of the subtree at v (children sorted, larger
   first), without the branch at `skip`; returns its length */
static int code(int v, int skip, int depth, int *out) {
  int kids[MAXN], len[MAXN], buf[MAXN][MAXN], k = 0, i, j, m = 0;
  for (i = v + 1; i < n; i++)
    if (par[i] == v && i != skip) {
      len[k] = code(i, skip, depth + 1, buf[k]); kids[k++] = i;
    }
  for (i = 1; i < k; i++)       /* insertion sort, larger first */
    for (j = i; j > 0; j--) {
      int a = j - 1, b = j, c = 0, t, s[MAXN];
      while (c < len[a] && c < len[b] && buf[a][c] == buf[b][c]) c++;
      if (c == len[b] || (c < len[a] && buf[a][c] > buf[b][c])) break;
      memcpy(s, buf[a], sizeof s); memcpy(buf[a], buf[b], sizeof s);
      memcpy(buf[b], s, sizeof s);
      t = len[a]; len[a] = len[b]; len[b] = t;
    }
  out[m++] = depth;
  for (i = 0; i < k; i++) {
    memcpy(out + m, buf[i], len[i] * sizeof(int)); m += len[i];
  }
  (void)kids;
  return m;
}

static int height[MAXN];
static int keep(void) {               /* is the root a centre? */
  int a = 0, b = 0, c = -1, i;
  for (i = n - 1; i >= 0; i--) height[i] = 0;
  for (i = n - 1; i > 0; i--)
    if (height[i] + 1 > height[par[i]]) height[par[i]] = height[i] + 1;
  for (i = 1; i < n; i++)
    if (par[i] == 0) {
      int h = height[i] + 1;
      if (h > a) { b = a; a = h; c = i; } else if (h > b) b = h;
    }
  if (a == b) return 1;
  if (a != b + 1) return 0;
  { /* two centres: root and c; keep the larger half at the root */
    int x[MAXN], y[MAXN], lx = code(0, c, 0, x), ly, i2;
    ly = code(c, -1, 0, y);
    for (i2 = 0; i2 < lx && i2 < ly; i2++)
      if (x[i2] != y[i2]) return x[i2] > y[i2];
    return lx >= ly;
  }
}

static int count_above(double x) {    /* Jacobs and Trevisan */
  double a[MAXN]; int cut[MAXN], i, pos = 0;
  for (i = 0; i < n; i++) { a[i] = -x; cut[i] = 0; }
  for (i = n - 1; i >= 0; i--) {
    int j, zero = -1;
    for (j = i + 1; j < n; j++)
      if (par[j] == i && !cut[j] && a[j] == 0.0) { zero = j; break; }
    if (zero >= 0) {
      a[zero] = 2.0; a[i] = -0.5; cut[i] = 1;
    } else {
      for (j = i + 1; j < n; j++)
        if (par[j] == i && !cut[j]) a[i] -= 1.0 / a[j];
    }
  }
  for (i = 0; i < n; i++) pos += a[i] > 0;
  return pos;
}

static void invariants(double *row) {
  int deg[MAXN] = {0}, size[MAXN], m[MAXN] = {0}, in[MAXN], out[MAXN];
  int dom[MAXN] = {0}, cov[MAXN] = {0}, i, mu = 0, gam = 0;
  int leaves = 0, Delta = 0, h1[MAXN] = {0}, h2[MAXN] = {0}, diam = 0;
  long wiener = 0;
  double lo, hi;
  for (i = 1; i < n; i++) { deg[i]++; deg[par[i]]++; }
  for (i = 0; i < n; i++) {
    leaves += deg[i] == 1; if (deg[i] > Delta) Delta = deg[i];
    size[i] = 1; in[i] = 1; out[i] = 0;
  }
  for (i = n - 1; i > 0; i--) {
    int p = par[i], h = h1[i] + 1;
    size[p] += size[i];
    wiener += (long)size[i] * (n - size[i]);
    if (!m[i] && !m[p]) { m[i] = m[p] = 1; mu++; }   /* greedy */
    in[p] += out[i];                                  /* DP */
    out[p] += in[i] > out[i] ? in[i] : out[i];
    if (h > h1[p]) { h2[p] = h1[p]; h1[p] = h; }
    else if (h > h2[p]) h2[p] = h;
  }
  for (i = 0; i < n; i++)
    if (h1[i] + h2[i] > diam) diam = h1[i] + h2[i];
  for (i = n - 1; i >= 0; i--)          /* greedy domination */
    if (!cov[i]) {
      int u = i ? par[i] : 0, j;
      dom[u] = 1; gam++; cov[u] = 1;
      if (u) cov[par[u]] = 1;
      for (j = 0; j < n; j++) if (par[j] == u) cov[j] = 1;
    }
  lo = sqrt((double)Delta) - 1e-9; hi = sqrt((double)n - 1) + 1e-9;
  for (i = 0; i < 60; i++) {
    double mid = 0.5 * (lo + hi);
    if (count_above(mid) >= 1) lo = mid; else hi = mid;
  }
  row[0] = n; row[1] = leaves; row[2] = Delta; row[3] = diam;
  row[4] = mu; row[5] = in[0] > out[0] ? in[0] : out[0];
  row[6] = gam; row[7] = 0.5 * (lo + hi); row[8] = (double)wiener;
}

int main(int argc, char **argv) {
  double row[9];
  long count = 0;
  int i;
  if (argc == 2 && strcmp(argv[1], "-") == 0) {  /* one tree */
    n = 0;
    while (n < MAXN && scanf("%d", &par[n]) == 1) n++;
    invariants(row);
    for (i = 0; i < 9; i++) printf("%.17g%c", row[i], i < 8 ? ' ' : '\n');
    return 0;
  }
  n = atoi(argv[1]);
  for (i = 0; i < n; i++) L[i] = i;   /* the path: first in BH order */
  do {
    parents();
    if (keep()) {
      invariants(row);
      fwrite(row, sizeof row, 1, stdout);
      count++;
    }
  } while (next_rooted());
  fprintf(stderr, "n = %d: %ld trees\n", n, count);
  return 0;
}
