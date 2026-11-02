# Textbook RSA meet-in-the-middle PoC

Python 3.9+, standard library only. Open this folder in VS Code, then run in its integrated terminal:

```sh
python3 -m unittest discover -v
python3 -m src.demo --prime-bits 30 --bound-a 1000 --bound-b 1000
python3 -m src.demo --show-secret
python3 -m src.experiments --trials 50 --output results/trials.csv
```

Equivalent Make targets: `make test`, `make demo`, `make experiments`.

## Method and assumptions

This educational implementation searches for `m = a * b`, with `1 <= a <= A`,
`1 <= b <= B`, and `m < n`. It stores `a^e mod n`, then looks up
`c * (b^e)^(-1) mod n`. Every match is verified by re-encryption. The attack
receives only `n`, `e`, `c`, `A`, and `B`; no secrets.
The generator samples `a` and `b` independently and uniformly from `[2, A]` and
`[2, B]`, requires `A * B < n`, and generates fresh RSA primes for every trial. This structured
message distribution guarantees an in-range representation; success on these
fixtures is not a success-rate estimate for uniform arbitrary plaintexts.
Noninvertible right-hand factors are skipped and counted. For the intended small
bounds (below both primes), every enumerated factor is invertible.
Skipping these factors means the search is not complete for all non-coprime
messages. Even when a representation exists, recovery is not guaranteed if all
of its eligible right-hand factors are noninvertible. A search can also return
no candidates when the plaintext has no eligible representation.

The code recovers plaintext, not a private key. It neither factors n nor attacks
RSA-OAEP. RSA primes are probabilistically checked using 20 Miller–Rabin rounds;
parameters are educational, not production security settings. Generation rejects
`p = q` and public exponents not coprime to `(p - 1) * (q - 1)`.

Time: `O(A + B)` modular-operation iterations with expected constant-time dictionary
lookup (plus output size); space `O(A)` stored factors. Modular arithmetic cost
also depends on modulus and exponent size. All matching factor pairs are kept;
multiple factor pairs may represent one message. Large bounds consume memory.

## Modules and experiment output

- src/rsa_utils.py: random RSA fixtures, primality testing, encryption.
- src/mitm_attack.py: public-input-only attack and timing statistics.
- src/demo.py: demonstration and independent ground-truth comparison.
- src/experiments.py: fresh-instance trials written incrementally to CSV.
- tests/: fixed example, alternate factors, no solution, invalid inputs,
  noninvertibility, RSA round trips, primality checks and random instances.

The attack result provides verified `(a, b, message)` tuples, total, build and
search times, the number of stored factors, and the count of skipped factors.
CSV columns are `trial_id`, `prime_bits_p`, `prime_bits_q`, `bound_a`,
`bound_b`, `n`, `e`, `ciphertext`, `original_message`, `candidate_count`,
`unique_candidate_count`, `ciphertext_valid_candidate_found`,
`original_message_recovered`, `elapsed_seconds`, `build_seconds`,
`search_seconds`, `table_entries`, and `skipped_noninvertible`.
`candidate_count` counts factor pairs; `unique_candidate_count` counts distinct
plaintexts. Timings exclude RSA generation and file I/O. No peak-memory metric is
claimed; table_entries counts stored factors, not bytes. Member C should measure
memory separately and record hardware/Python version for reported experiments.

## Academic provenance and remaining review

Method reference: Boneh, Joux and Nguyen, *Why Textbook ElGamal and RSA Encryption
Are Insecure*, Section 1.2. Member A must compare this bounded-product teaching
implementation against the assigned paper before finalizing theoretical claims.
Do not treat this README as a reproduction of every experiment in that paper.

This project was generated with OpenAI ChatGPT/Codex assistance (implementation,
tests and documentation). Review every module and disclose actual AI usage in
the course report according to course instructions. No third-party source code
or cryptographic implementation library is bundled.
