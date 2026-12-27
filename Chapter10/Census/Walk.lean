import Census.Check

/-! The walk of Chapter 6 through all trees on `n` vertices, on one
number instead of a list: the hexadecimal digits of `H` are the
levels of the vertices 1, 2, ..., n - 1 in preorder. Nothing in this
file is proved to be right. Whatever tree the walk produces, the
check decides about that tree. -/

namespace Walk

def digit (H i : ℕ) : ℕ := (H >>> (4 * i)) &&& 15

/-- The largest of the last `k` digits. -/
def height (H : ℕ) : ℕ → ℕ
  | 0 => 0
  | k + 1 => force (height H k) fun h => force (digit H k) fun d =>
      bif Nat.ble d h then h else d

/-- The path 1, 2, ..., h. -/
def path : ℕ → ℕ
  | 0 => 0
  | h + 1 => path h * 16 + (h + 1)

/-- The digits from the second child of the root on. -/
def rest (H : ℕ) : ℕ → ℕ
  | 0 => 0
  | i + 1 => bif Nat.beq (digit H i) 1 then i + 1 else rest H i

/-- Is this rooted tree the representative of its free tree? -/
def canonical (n H r : ℕ) : Bool :=
  let a := n - 1 - r
  let first := H >>> (4 * r) - 16 ^ a / 15
  let other := H &&& (16 ^ r - 1)
  force (height first a) fun h => force (height other r) fun g =>
    bif Nat.beq h g
      then bif Nat.beq a (r + 1)
        then Nat.ble first other else Nat.ble a r
      else Nat.ble h g

/-- How many digits back is the digit `l`? -/
def back (H l : ℕ) : ℕ → ℕ → ℕ
  | 0, j => j
  | f + 1, j => bif Nat.beq (digit H j) l then j + 1
      else back H l f (j + 1)

/-- Append `r` digits: `S`, with its `j` digits, again and again. -/
def fill (S j : ℕ) : ℕ → ℕ → ℕ → ℕ
  | 0, H, _ => H
  | f + 1, H, r => bif Nat.ble j r
      then force (H * 16 ^ j + S) fun H => fill S j f H (r - j)
      else H * 16 ^ r + S >>> (4 * (j - r))

/-- One step of Beyer and Hedetniemi at the digit `k`. -/
def raise (H k : ℕ) : ℕ :=
  force (H >>> (4 * (k + 1))) fun P =>
  force (back P (digit H k - 1) 16 0) fun j =>
  force (P &&& (16 ^ j - 1)) fun S => fill S j 16 P (k + 1)

/-- Move on to the next representative. -/
def settle (n H : ℕ) : ℕ :=
  force (rest H (n - 2)) fun r =>
  bif canonical n H r then H else
    force (raise H r) fun G =>
    bif Nat.ble (digit H r) 2 then G else
      force (rest G (n - 2)) fun r =>
      force (height (G >>> (4 * r)) (n - 1 - r)) fun h =>
      G >>> (4 * h) * 16 ^ h + path h

/-- The number of ones at the end. -/
def ones (H : ℕ) : ℕ → ℕ → ℕ
  | 0, k => k
  | f + 1, k => bif Nat.beq (digit H k) 1 then ones H f (k + 1)
      else k

/-- The next tree, or 0 after the last. -/
def next (n H : ℕ) : ℕ :=
  force (ones H 16 0) fun k =>
  bif Nat.beq (H >>> (4 * k)) 0 then 0
    else force (raise H k) fun G => settle n G

/-- The first tree: the path, rooted at its center. -/
def first (n : ℕ) : ℕ :=
  let k := (n + 1) / 2 - 1
  settle n (path (n / 2) * 16 ^ k + path k)

/-- Parents from levels; `last` holds the last vertex on each
level. -/
def parents (n H : ℕ) : ℕ → ℕ → ℕ → ℕ
  | 0, _, P => P
  | k + 1, last, P =>
    force (digit H k) fun l =>
    force (last >>> (5 * (l - 1)) &&& 31) fun p =>
    force (last &&& (32 ^ l - 1) ||| (n - 1 - k) <<< (5 * l))
      fun last =>
    force (P ||| p <<< (5 * (n - 1 - k))) fun P =>
      parents n H k last P

end Walk
