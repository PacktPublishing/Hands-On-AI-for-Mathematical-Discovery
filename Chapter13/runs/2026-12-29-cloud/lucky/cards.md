# 2 cards to review

## K001: template

Do statements from this template say what their claims say? (approve
/ reject)

- template:
  a52212d4a3b9c1093b7feaa063a3e666129134adddc387a445d4429cc96f43bf
- example_claim: lucky = {2, 3, 5, 11, 17, 41, 163}
example_statement:

```
∀ p : ℕ, p.Prime →
    ((∀ n ≤ p - 2, (n ^ 2 + n + p).Prime) ↔
      p ∈ ({2, 3, 5, 11, 17, 41, 163} : Finset ℕ))
```


## K002: survivors

For each claim: open, known, trivial, or pursue?

- claims:
  {'C001': 'lucky = {2, 3, 5, 11, 17, 41}  [certified: n = 2..2000; validated: n = 2..2000; survived_search: n = 2001..100000, searched; supported: n = 2..100]'}
