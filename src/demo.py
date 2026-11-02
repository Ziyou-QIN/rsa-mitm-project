import argparse
import json
from .rsa_utils import generate_rsa_parameters, generate_structured_message, encrypt
from .mitm_attack import mitm_attack


def parser():
    p = argparse.ArgumentParser(description="Educational textbook RSA MITM")
    p.add_argument("--prime-bits", type=int, default=30)
    p.add_argument("--bound-a", type=int, default=1000)
    p.add_argument("--bound-b", type=int, default=1000)
    p.add_argument("--show-secret", action="store_true")
    return p


def trial(bits, bound_a, bound_b):
    key = generate_rsa_parameters(bits)
    a, b, message = generate_structured_message(key['n'], bound_a, bound_b)
    c = encrypt(message, key['e'], key['n'])
    result = mitm_attack(key['n'], key['e'], c, bound_a, bound_b)
    record = dict(prime_bits_p=key['p'].bit_length(), prime_bits_q=key['q'].bit_length(),
                  bound_a=bound_a, bound_b=bound_b, n=key['n'], e=key['e'], ciphertext=c,
                  original_message=message, candidate_count=len(result.candidates),
                  unique_candidate_count=len({x[2] for x in result.candidates}),
                  ciphertext_valid_candidate_found=bool(result.candidates),
                  original_message_recovered=any(x[2] == message for x in result.candidates),
                  elapsed_seconds=result.elapsed_seconds, build_seconds=result.build_seconds,
                  search_seconds=result.search_seconds, table_entries=result.table_entries,
                  skipped_noninvertible=result.skipped_noninvertible)
    return record, result, dict(a=a, b=b, **key)


def main():
    p = parser()
    args = p.parse_args()
    try:
        record, result, secret = trial(args.prime_bits, args.bound_a, args.bound_b)
    except ValueError as exc:
        p.error(str(exc))
    if not args.show_secret:
        record.pop('original_message')
    record['candidate_messages'] = sorted({x[2] for x in result.candidates})
    if args.show_secret:
        record['test_fixture_secrets'] = secret
    print(json.dumps(record, indent=2))
    return 0 if record['original_message_recovered'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
