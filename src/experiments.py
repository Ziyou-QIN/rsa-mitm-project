import argparse
import csv
from pathlib import Path
from .demo import trial


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--prime-bits', type=int, default=30)
    p.add_argument('--bound-a', type=int, default=1000)
    p.add_argument('--bound-b', type=int, default=1000)
    p.add_argument('--trials', type=int, default=50)
    p.add_argument('--output', default='results/trials.csv')
    args = p.parse_args()
    if args.trials < 1:
        p.error('trials must be positive')
    # Generate the first instance before opening the output: invalid parameters
    # must not truncate an existing results file.
    try:
        first_row, _, _ = trial(args.prime_bits, args.bound_a, args.bound_b)
    except ValueError as exc:
        p.error(str(exc))
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    success = 0
    with path.open('w', newline='') as f:
        writer = None
        for i in range(args.trials):
            if i == 0:
                row = first_row
            else:
                try:
                    row, _, _ = trial(args.prime_bits, args.bound_a, args.bound_b)
                except ValueError as exc:
                    p.error(str(exc))
            row = dict(trial_id=i+1, **row)
            if writer is None:
                writer = csv.DictWriter(f, fieldnames=list(row))
                writer.writeheader()
            writer.writerow(row)
            f.flush()
            success += row['original_message_recovered']
    print(f'Recovered {success}/{args.trials}; CSV: {path}')


if __name__ == '__main__':
    main()
