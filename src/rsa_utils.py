"""Educational textbook RSA instance generation (not production cryptography)."""
import math
import secrets


def is_probable_prime(n, rounds=20):
    if rounds < 1:
        raise ValueError("rounds must be positive")
    if n < 2:
        return False
    for prime in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % prime == 0:
            return n == prime
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(rounds):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def generate_prime(bits):
    if bits < 3:
        raise ValueError("bits must be >= 3")
    while True:
        candidate = secrets.randbits(bits) | (1 << (bits - 1)) | 1
        if is_probable_prime(candidate):
            return candidate


def generate_rsa_parameters(bits=30):
    if bits < 30:
        raise ValueError("course instances require prime-bits >= 30")
    e = 65537
    while True:
        p, q = generate_prime(bits), generate_prime(bits)
        phi = (p - 1) * (q - 1)
        if p != q and math.gcd(e, phi) == 1:
            return dict(p=p, q=q, n=p*q, e=e, d=pow(e, -1, phi))


def encrypt(message, e, n):
    if n <= 1 or e <= 0 or not 0 <= message < n:
        raise ValueError("invalid RSA input")
    return pow(message, e, n)


def generate_structured_message(n, bound_a, bound_b):
    if min(bound_a, bound_b) < 2 or bound_a * bound_b >= n:
        raise ValueError("bounds must be >= 2 and A*B < n")
    a = secrets.randbelow(bound_a - 1) + 2
    b = secrets.randbelow(bound_b - 1) + 2
    # No rejection sampling: record genuinely independent bounded factors.
    return a, b, a*b
