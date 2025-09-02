
import argparse, json
from .core import load_transactions, summarize, find_anomalies

def main(argv=None):
    parser = argparse.ArgumentParser(description='Analyze payment transaction CSVs.')
    parser.add_argument('csv', help='Path to transactions CSV')
    parser.add_argument('--high', type=float, default=1000.0, help='High-amount threshold')
    parser.add_argument('--dup-min', type=int, default=2, help='Minutes window to flag duplicates')
    parser.add_argument('--json', action='store_true', help='Output JSON instead of pretty text')
    args = parser.parse_args(argv)

    txns = load_transactions(args.csv)
    summary = summarize(txns)
    anomalies = {k: [t.__dict__ | {'timestamp': t.timestamp.isoformat()} for t in v]
                 for k, v in find_anomalies(txns, args.high, args.dup_min).items()}

    if args.json:
        print(json.dumps({'summary': summary, 'anomalies': anomalies}, indent=2))
    else:
        print('=== Summary ===')
        for k, v in summary.items():
            print(f'{k}: {v}')
        print('\n=== Anomalies ===')
        if not anomalies:
            print('None')
        else:
            for k, lst in anomalies.items():
                print(f'- {k}: {len(lst)} records')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
