#!/usr/bin/env python3
"""Plot saved sweep users only; never execute allocation policies."""
import argparse
import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=Path(__file__).resolve().parents[2]/'obsoloted-trajectories/incremental-drf/sweep-batch-01')
    args = parser.parse_args()
    root = args.results
    out = root/'service-scatterplots'
    out.mkdir(exist_ok=True)
    spreads = ('0.05', '0.15', '0.25')
    policies = ('dpdrf', 'reset_drf', 'nonreset_drf')
    titles = ('DPDRF (7.5% nominal reserve)', 'Resetting DRF', 'Non-resetting DRF')
    colors = ('#bd3d71', '#1765ad', '#d18414')
    times = {'one_second': ('1-second mean session', 1),
             'one_minute': ('60-second mean session', 60)}
    data = defaultdict(list)
    audit = []
    for spread in spreads:
        for capacity in (1, 2, 4):
            for rep in (0, 1):
                with gzip.open(root/f's{spread}-c{capacity}-r{rep}'/'users.csv.gz', 'rt') as f:
                    rows = list(csv.DictReader(f))
                for row in rows:
                    if row['timing'] not in times or not int(row['completed']):
                        continue
                    duration = float(row['observed_duration'])
                    assert duration > 0
                    ds, avg, integ = (float(row[k]) for k in ('ds', 'average_share', 'integrated_share'))
                    assert np.isclose(avg*duration, integ, rtol=1e-10, atol=1e-13)
                    data[(spread, capacity, row['timing'], row['policy'])].append(
                        (ds, avg, integ, duration, rep, int(row['user_id'])))
    # Match completed cohorts exactly; preserve each zero-service observation.
    for spread in spreads:
        for capacity in (1, 2, 4):
            for timing in times:
                cohorts = [{(v[4], v[5]) for v in data[spread, capacity, timing, policy]} for policy in policies]
                assert cohorts[0] == cohorts[1] == cohorts[2]
                for policy in policies:
                    vals = data[spread, capacity, timing, policy]
                    audit.append(dict(spread=spread, capacity=capacity, timing=timing, policy=policy,
                                      completed_users=len(vals), zero_service=sum(v[2] == 0 for v in vals)))
    for timing, (time_label, seconds) in times.items():
        for metric in ('average', 'accumulated'):
            # Common limits across all capacities and spreads for this metric/timing.
            xmax = 100*max(v[0] for key, vals in data.items() if key[2] == timing for v in vals)
            ymax = 100*max(v[1] if metric == 'average' else v[2]*seconds
                           for key, vals in data.items() if key[2] == timing for v in vals)
            for capacity in (1, 2, 4):
                fig, axes = plt.subplots(3, 3, figsize=(13.5, 10), sharex=True, sharey=True,
                                         layout='constrained')
                for ri, spread in enumerate(spreads):
                    for ci, (policy, title, color) in enumerate(zip(policies, titles, colors)):
                        ax = axes[ri, ci]
                        vals = np.asarray(data[spread, capacity, timing, policy])
                        x = 100*vals[:, 0]
                        y = 100*(vals[:, 1] if metric == 'average' else vals[:, 2]*seconds)
                        # Sorting before drawing makes the rendering deterministic.
                        order = np.lexsort((vals[:, 5], vals[:, 4], x))
                        ax.scatter(x[order], y[order], s=3, alpha=.18, color=color,
                                   linewidths=0, rasterized=True)
                        if metric == 'average':
                            ax.plot([0, xmax], [0, xmax], '--', color='#333333', lw=.8)
                        ax.set_yscale('symlog', linthresh=1.)
                        ax.set_ylim(-.025, max(1., ymax)*1.1)
                        ax.set_xlim(0, xmax*1.025)
                        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}'))
                        ax.grid(alpha=.2)
                        zero = int(np.sum(y == 0))
                        ax.set_title(f'{title}\n{len(vals):,} users; {zero:,} zero service', fontsize=9)
                        if ci == 0:
                            ax.set_ylabel(f'Reference spread {spread}', fontsize=10)
                fig.supxlabel(r'Per-task dominant share $ds_i$ (%)', fontsize=12)
                ylabel = (r'Session-average dominant share $J_i / T_i$ (%)' if metric == 'average'
                          else r'Accumulated dominant-share service $J_i$ (%·seconds)')
                fig.supylabel(ylabel, fontsize=12)
                foot = ('Dashed line: one task throughout session. ' if metric == 'average' else '')
                fig.suptitle(f'{time_label}; capacity ×{capacity} — {metric} service\n'
                             'Each dot is one completed user; two workload repetitions pooled; zero service included\n'
                             +foot+'Y-axis linear to 1, logarithmic above; common axes across capacities', fontsize=11)
                fig.savefig(out/f'{metric}-{timing}-capacity-{capacity}.png', dpi=150)
                plt.close(fig)
    (out/'validation.json').write_text(json.dumps(dict(
        source='Existing sweep-batch-01 users.csv.gz; no simulations executed',
        paired_completed_cohorts=True, service_integral_identity=True,
        zero_service_included=True, right_censored_sessions_excluded=True,
        integrated_service_units='Saved normalized-time integrals multiplied by seconds per normalized unit',
        counts=audit), indent=2)+'\n')
    text = '''# Per-user service scatterplots

These figures use only the saved sweep-batch-01 user records. Each point represents one completed session, with equal weight per user; both independent workload repetitions are pooled. Users with zero service are included. Sessions still active at the observation horizon are excluded from these completed-session comparisons. All three algorithms have exactly the same completed-user cohort within each condition.

Columns identify the algorithms; rows identify the reference demand-generation spread (0.05, 0.15, 0.25). This spread parameter is not the standard deviation of the capacity-normalized dominant shares. Every plot uses per-task dominant share on the horizontal axis. Limits are identical across algorithms, spreads and capacities for a given metric and timescale. The vertical axis is linear up to 1 and logarithmic above it.

Session-average service is the accumulated dominant-share service divided by session duration. Its dashed diagonal represents one task throughout the session. Accumulated service is reported in percentage-point seconds, converting the saved normalized-time integral using 1 or 60 seconds per time unit; it is not divided by duration. Longer sessions can therefore accumulate more service. These are complementary empirical views, not a temporal max-min theorem.

'''
    for timing, (label, _) in times.items():
        text += f'## {label}\n\n'
        for cap in (1, 2, 4):
            text += f'### Capacity ×{cap}\n\n'
            for metric in ('average', 'accumulated'):
                text += f'![{metric.title()} service, {label}, capacity ×{cap}]({metric}-{timing}-capacity-{cap}.png)\n\n'
    text += ('Reproduce with `python obsoloted-trajectories/incremental-drf/plot_sweep_service.py` '
             'after extracting the existing raw archive. This postprocessing command does not run experiments. '
             'Validation counts and cohort/integral checks are in [validation.json](validation.json).\n')
    (out/'README.md').write_text(text)
    print(f'Generated 12 figures from {len(audit)} condition/policy groups in {out}')


if __name__ == '__main__':
    main()
