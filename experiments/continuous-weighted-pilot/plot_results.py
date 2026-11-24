"""Individual event values; range is algorithm phases, not time-window smoothing."""
import argparse
import csv
import io
import zipfile
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=Path(__file__).resolve().parent / 'results')
    args = parser.parse_args()
    with zipfile.ZipFile(args.results / 'raw_outputs.zip') as archive:
        rows = list(csv.DictReader(io.TextIOWrapper(archive.open('event_detail.csv'))))
    columns = [name for name in rows[0] if name.startswith('published_phase_')]
    x = [int(row['event_index']) for row in rows]
    values = [[100 * float(row[col]) for col in columns] for row in rows]
    lower = [min(v) for v in values]
    upper = [max(v) for v in values]
    mean = [sum(v) / len(v) for v in values]
    plt.rcParams.update({'svg.hashsalt': 'dpdrf-continuous-weighted', 'font.size': 11})
    fig, axis = plt.subplots(figsize=(11, 4.8))
    axis.fill_between(x, lower, upper, step='post', color='#e65100', alpha=.16,
                      label='Published method: range across 8 random threshold choices')
    axis.step(x, mean, where='post', color='#e65100', linewidth=1,
              label='Published method: mean across threshold choices')
    axis.step(x, [100 * float(row['dpdrf']) for row in rows], where='post', color='#1565c0',
              linewidth=1, label='DPDRF: integer tasks, 10% departure trigger')
    axis.set(xlim=(1, len(rows)), ylim=(0, 102), ylabel='Resource utilization (%)',
             xlabel='Consecutive arrivals and departures (run 0, first 5,000 events)',
             title='One resource: matched event streams, continuous competitor allocations')
    axis.grid(alpha=.2)
    axis.legend(loc='lower right', fontsize=9)
    fig.tight_layout()
    fig.savefig(args.results / 'utilization_events.png', dpi=150)
    fig.savefig(args.results / 'utilization_events.svg', metadata={'Date': None})
    plt.close(fig)


if __name__ == '__main__':
    main()
