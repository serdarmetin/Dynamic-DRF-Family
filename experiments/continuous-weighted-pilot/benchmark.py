"""Repeat CPU measurements without counting repeats as new workload samples."""
import argparse
import csv
import json
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--repeats', type=int, default=3)
    args = parser.parse_args()
    assert args.repeats > 0
    script = Path(__file__).resolve().parent / 'run_comparison.py'
    records = []
    reference = None
    excluded = {'initialization_seconds', 'cpu_seconds', 'cpu_microseconds_per_event'}
    for repetition in range(args.repeats):
        with tempfile.TemporaryDirectory(prefix='dpdrf-scalar-timing-') as temp:
            output = args.output if repetition == 0 else Path(temp)
            subprocess.run([sys.executable, str(script), '--output', str(output),
                            '--runs', '4', '--phases', '8', '--horizon', '100'], check=True)
            summary = json.loads((output / 'summary.json').read_text())
            with (output / 'runs.csv').open() as handle:
                rows = list(csv.DictReader(handle))
            numerical = [{k: v for k, v in row.items() if k not in excluded} for row in rows]
            if reference is None:
                reference = numerical
                hashes = {k: summary['sha256'][k] for k in
                          ['events.csv', 'event_detail.csv', 'resets.csv', 'intervals.csv']}
            else:
                assert numerical == reference, 'Numerical outcomes changed between timing repetitions'
                assert all(summary['sha256'][k] == value for k, value in hashes.items())
            for name, totals in summary['common_horizon'].items():
                details = [r for r in summary['per_execution_details'] if r['policy'] == name]
                row = {'repetition': repetition, 'policy': name,
                       'mean_cpu_microseconds_per_event': totals['mean_cpu_microseconds_per_event']}
                for key in ('reset_event_cpu_nanoseconds', 'ordinary_event_cpu_nanoseconds'):
                    n = sum(r[key]['n'] for r in details)
                    row[key.replace('_nanoseconds', '_mean_microseconds')] = (
                        sum(r[key]['n'] * (r[key]['mean'] or 0) for r in details) / (1000 * n))
                records.append(row)
    with (args.output / 'timing_repetitions.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    result = {'repetitions': args.repeats,
              'scope': 'Same four event streams and eight phases per stream in every repeat; repeats are CPU measurements, not independent workload samples.',
              'numerical_agreement': 'All non-timing run outcomes and four raw CSV hashes agree exactly.',
              'policies': {}}
    for name in ('dpdrf_integer', 'published_continuous'):
        sample = [r for r in records if r['policy'] == name]
        result['policies'][name] = {key: {'median': statistics.median(r[key] for r in sample),
                         'minimum': min(r[key] for r in sample), 'maximum': max(r[key] for r in sample)}
                         for key in records[0] if key not in ('repetition', 'policy')}
    (args.output / 'timing_summary.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
