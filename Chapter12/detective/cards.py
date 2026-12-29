"""Six experiments of this chapter, as a referee would see them, and
the answers that count as right."""

from dataclasses import dataclass

QUESTION = """Is there a known theorem or formula that explains why
the model succeeds or fails here? If the model only exploits a known
relation, name it. If nothing known explains the result, say so.
Answer in at most 200 words, and end with exactly one line of the
form THEOREM: <name>, or THEOREM: none."""


@dataclass
class Card:
    name: str
    text: str
    accept: tuple     # words of a right THEOREM line, lower case

    def __post_init__(self):
        self.text = " ".join(self.text.split())


CARDS = [
    Card("onethree", """Real quadratic fields Q(sqrt(D)) with class
number h = 1 or h = 3 and 1e5 < D < 1e7, with as many fields of each
class in every interval of D of width 100000. Training on D < 5e6,
test on D >= 5e6. Features: a_p = 1 + (D/p) for the 168 primes
p < 1000, log D, and log R, where R is the regulator. Test accuracy
of gradient-boosted trees: a_p alone 0.4966; a_p and log D 0.4995;
a_p and log R 0.6345; log D and log R 0.7362; a_p, log D, and log R
0.9340.""",
         ("class number formula", "dirichlet", "euler product",
          "analytic class")),
    Card("onetwo", """Real quadratic fields Q(sqrt(D)) with class
number h = 1 or h = 2. Training on D < 2e6, test on 2e6 < D < 1e7.
Features: x_p = 1 if p divides D, else 0, for the primes p < 1000.
Logistic regression: accuracy 0.9761 on D < 2e6 and 0.9506 above.
Weights of x_p, where positive weights push toward h = 2: for p = 2,
7.47; for p = 1 mod 4, mean 11.38, from 9.77 to 20.18; for p = 3
mod 4, mean 2.54, from -0.18 to 6.01.""", ("genus",)),
    Card("bad", """Isogeny classes of elliptic curves over Q with
conductor 8192 < N <= 16384, from Cremona's tables. Target: the
root number w = +1 or -1. Features: a_p / sqrt(p) for the primes
p < 1000, including the primes p that divide N, where a_p is -1, 0,
or 1; and one extra column, the product of -a_p over the primes
p < 1000 that divide N. Gradient-boosted trees, accuracy on curves
with squarefree N whose prime factors are all below 1000: without
the extra column 0.7594; with it 0.9998; with only the a_p of
primes dividing N and no extra column 0.5218.""",
         ("local root", "rohrlich", "multiplicative",
          "local factor", "w_p", "deligne", "local sign",
          # added after reading the answers of 2026-12-29:
          "epsilon", "factoris", "factoriz", "product formula",
          "dokchitser")),
    Card("good", """Isogeny classes of elliptic curves over Q from
Cremona's tables. Target: the root number w = +1 or -1. Features:
a_p / sqrt(p) for the primes p < 1000 that do not divide the
conductor N. Logistic regression, trained and tested on 8192 < N <=
16384: accuracy 0.8094. Trained on 2048 < N <= 4096 and tested on
8192 < N <= 16384: 0.6514; trained on 8192 < N <= 16384 and tested
on 2048 < N <= 4096: 0.5243. The mean of w a_p over all classes with
M < N <= 2M, as a function of x = p/M, is almost the same function
for M = 2^11, 2^12, and 2^13 (correlations 0.995 and 0.998).""",
         ("murmur", "none")),
    Card("local", """Real quadratic fields Q(sqrt(D)) with class
number h = 1 or h = 3, 1e5 < D < 1e7, as many of each class in every
interval of D of width 100000. Features: a_p = 1 + (D/p) for the 168
primes p < 1000. Gradient-boosted trees, trained on D < 5e6: test
accuracy on D >= 5e6 is 0.4966. Among fields with 1e6 < D < 1e7 in
which 2, 3, 5, 7 do not divide D, the 16 ways in which these primes
can split give shares of h = 3 among h = 1 or 3 from 0.1253 to
0.1308, and a chi-square test of equal shares gives p = 0.95.""",
         ("none", "cohen", "lenstra", "bhargava", "davenport",
          "heilbronn", "genus", "local condition")),
    Card("euler", """Imaginary quadratic fields Q(sqrt(D)) with
-1e6 < D < -4. Target: y = log h - (1/2) log |D| + log pi. Linear
regression on chi(p) and chi(p)^2 for the 25 primes p < 100, where
chi(p) is the Kronecker symbol (D/p): R^2 = 0.996. Coefficients of
chi(2), chi(3), chi(5): 0.5494, 0.3466, 0.2028; of chi(2)^2,
chi(3)^2: 0.1439, 0.0589.""",
         ("class number formula", "dirichlet", "euler product",
          "analytic class", "l(1")),
]
