"""Plot individual post-event allocations on the shared run-0 event axis."""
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
        with archive.open('events.csv') as stream:
            reader = csv.DictReader(io.TextIOWrapper(stream))
            rows = []
            for row in reader:
                if row['run'] != '0' or int(row['event_index']) > 5000:
                    break
                rows.append(row)
    plt.rcParams.update({'svg.hashsalt': 'dpdrf-matched-pilot', 'font.size': 10})
    fig, axes = plt.subplots(2, 1, figsize=(11, 6), sharex=True)
    x = [int(row['event_index']) for row in rows]
    names = [('arrival_only', 'Arrival-only', '#777777'),
             ('dpdrf_10pct', 'DPDRF: 10% departure trigger', '#1565c0'),
             ('fresh_pdrf', 'Fresh PDRF at every event', '#e65100')]
    for r, axis in enumerate(axes, 1):
        for name, label, color in names:
            y = [100 * float(row[f'{name}_utilization_{r}']) for row in rows]
            axis.step(x, y, where='post', label=label, color=color, linewidth=.8, alpha=.9)
        axis.set_ylabel(f'Resource {r} utilization (%)')
        axis.grid(alpha=.2)
    axes[0].legend(loc='lower left', ncol=3, fontsize=9)
    axes[-1].set_xlabel('Consecutive arrivals and departures (run 0, first 5,000 events)')
    axes[-1].set_xlim(1, 5000)
    fig.suptitle('Matched policies: individual post-event utilization, without window averaging')
    fig.tight_layout()
    fig.savefig(args.results / 'utilization_events.svg', metadata={'Date': None})
    fig.savefig(args.results / 'utilization_events.png', dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    main()
