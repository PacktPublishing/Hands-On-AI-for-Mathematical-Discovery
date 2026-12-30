# 4 cards to review

## K001: library, claim C045

Does the cited result settle the claim? (holds / fails / no)

- claimed: lambda1 >= sqrt(Delta)
- result: Chapter 10, Discovery/Eigenvalue.lean, sqrt_degree_le
- artifact:
  d1a2623637c0eede7ead8ce1f3916eb77eb374a2a537adef66895c7f78ec1078

## K002: library, claim C055

Does the cited result settle the claim? (holds / fails / no)

- claimed: lambda1 + mu >= sqrt(n - 1) + 1
- result: Chapter 10, Discovery/Refutation.lean, not_conjecture
- artifact:
  e95fd3884abe666a4f9a45b84fb5f4c36d7e6b7d4a99d6ec3df4c0cd68b2abca

## K003: template

Do statements from this template say what their claims say? (approve
/ reject)

- template:
  24af92915e316c9a3da94ce76bd2e0b67645fed604b5bf9936833322e8eed193
- example_claim: lambda1 + mu >= sqrt(n - 1) + 1
example_statement:

```
∀ (n : ℕ) (p : ℕ → ℕ), 3 ≤ n →
    (∀ i < n, 0 < i → p i < i) →
    (√(((n : ℝ) - (1 : ℝ))) + (1 : ℝ)) ≤
      (lambdaOne (treeOn n p) + (matchingNumber (treeOn n p) : ℝ))
```


## K004: survivors

For each claim: open, known, trivial, or pursue?

- claims:
  {'C001': 'leaves <= n - diam + 1  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C002': 'leaves <= alpha  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C003': 'leaves >= alpha - mu + 1  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C004': 'leaves >= Delta  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C005': 'leaves >= 2*(n/diam) - 1  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C007': 'leaves >= alpha - gamma - 1  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C010': 'Delta >= n/gamma - 1  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C013': 'Delta >= n/alpha  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C014': 'Delta >= diam/mu  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C015': 'Delta >= 2*(mu/n) + 1  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C016': 'Delta >= 0.5*(n/alpha) + 1  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C017': 'Delta >= 0.5*(diam/mu) + 1  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C019': 'Delta >= gamma/mu + 1  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C026': 'diam >= 2*(mu/gamma)  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C027': 'diam >= 2*(n/leaves) - 1  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C033': 'mu <= n - alpha  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C034': 'mu >= n - alpha  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C035': 'gamma <= mu  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C037': 'gamma >= sqrt(mu)  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C038': 'gamma >= 2*(mu/diam)  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C039': 'gamma >= alpha/Delta  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C040': 'gamma >= 0.5*(alpha - leaves) + 1  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C042': 'gamma >= 2*(mu/alpha)  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C043': 'gamma >= 0.5*(diam - alpha) + 1  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C045': 'lambda1 >= sqrt(Delta)  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C046': 'wiener >= Delta*alpha  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C047': 'wiener >= alpha*leaves  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C048': 'wiener >= n + 1  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C049': 'wiener >= mu + n  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C050': 'wiener >= 2*(diam)  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C051': 'wiener >= mu*n + 1  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C052': 'wiener >= alpha*diam  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C053': 'wiener >= 2*(Delta*mu)  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C054': 'wiener >= 2*(alpha*mu)  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C056': 'lambda1^2 >= (2*(n-1)/n)^2  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C057': 'lambda1^2 >= 1 + n/(mu+2)  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C058': 'lambda1^2 >= (n - mu)/(mu+1) + 1  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C059': 'lambda1^2 >= 2  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C076': 'lambda1^2 >= 4*mu/n  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C079': 'lambda1^2 >= 4*mu/(n+mu)  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C081': 'lambda1^2 >= (n-1)/mu  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C083': 'lambda1^2 >= 2 + (2*mu - n)/5  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C084': 'lambda1^2 >= 2 + (sqrt(mu)-1)/10  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C085': 'lambda1^2 >= 2 + (2*mu - n)/10  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C086': 'lambda1^2 >= 1 + mu/10  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]', 'C087': 'lambda1^2 >= 2 + 0.3*(n-3)/(mu+1)  [certified: n = 3..16; validated: n = 3..16; survived_search: n = 17..24, searched; supported: n = 3..10]'}
