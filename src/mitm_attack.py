"""Public-input-only multiplicative plaintext search."""
from dataclasses import dataclass
from time import perf_counter


@dataclass
class AttackResult:
    candidates: list
    elapsed_seconds: float
    build_seconds: float
    search_seconds: float
    table_entries: int
    skipped_noninvertible: int


def mitm_attack(n, e, ciphertext, bound_a, bound_b):
    if n <= 1 or e <= 0 or not 0 <= ciphertext < n:
        raise ValueError("invalid public RSA parameters")
    if min(bound_a, bound_b) < 1:
        raise ValueError("bounds must be positive")
    start = perf_counter()
    table = {}
    for a in range(1, bound_a + 1):
        table.setdefault(pow(a, e, n), []).append(a)
    built = perf_counter()
    candidates, skipped = [], 0
    for b in range(1, bound_b + 1):
        try:
            inverse = pow(pow(b, e, n), -1, n)
        except ValueError:
            skipped += 1
            continue
        for a in table.get(ciphertext * inverse % n, ()):
            message = a * b
            if message < n and pow(message, e, n) == ciphertext:
                candidates.append((a, b, message))
    end = perf_counter()
    return AttackResult(candidates, end-start, built-start, end-built,
                        sum(map(len, table.values())), skipped)
