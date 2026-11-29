# Historical publication helper: retained for provenance, not for updating current documentation.
#!/usr/bin/env python3
"""Publish-facing text changes, only after full sweep validation."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'obsoloted-trajectories/incremental-drf/unreserved-sweep-results'
REPORT='obsoloted-trajectories/incremental-drf/unreserved-sweep-results/README.md'
GALLERY='obsoloted-trajectories/incremental-drf/unreserved-sweep-results/SCATTERPLOTS.md'


def main():
    v=json.loads((OUT/'presentation_validation.json').read_text())
    assert v['aggregate_cells']==108 and v['all_policy_trials']==216
    h=json.loads((OUT/'highlights.json').read_text())
    gain=h['utilization_gain_range_pp'];ratio=h['recomputation_ratio_range']
    p=ROOT/'README.md';s=p.read_text()
    s=s.replace('The study compares DPDRF with non-resetting and release-all resetting DRF',
                'The study compares reserved and unreserved DPDRF with non-resetting and release-all resetting DRF')
    s=s.replace('- [Unreserved catch-up](obsoloted-trajectories/incremental-drf/unreserved-catchup-results/README.md): matched four-policy comparison isolating the reserve at two capacity scales.\n','')
    s=s.replace('- [Current numerical report](obsoloted-trajectories/incremental-drf/sweep-batch-01/README.md): the three-policy demand-spread/capacity sweep, comparisons, and validation.',
                f'- [Current numerical report]({REPORT}): complete four-policy demand-spread/capacity comparison, validation and buffer accounting.')
    s=s.replace('- [Service scatterplots](obsoloted-trajectories/incremental-drf/sweep-batch-01/service-scatterplots/README.md): session-average and accumulated service, with matched axes and user cohorts.',
                f'- [Service scatterplots]({GALLERY}): all four policies, session-average and accumulated service, with matched axes and user cohorts.')
    s=s.replace('The first sweep, scatterplots and small unreserved catch-up are complete.',
                'The full four-policy sweep and scatterplots are complete.')
    p.write_text(s)
    p=ROOT/'DPDRF-model.md';s=p.read_text()
    before=s[s.index('## 1.'):s.index('## 3.')]
    s=s.replace('### 3.1 Three policies and matched observation','### 3.1 Policies and matched observation')
    anchor='These are specified dynamic adaptations.'
    s=s.replace(anchor,'Reserved and unreserved extended DPDRF use the same cutoff arrival and net-change rules; only the extension reserve differs (7.5% versus zero). The full numerical comparison contains both variants alongside the two DRF adaptations.\n\n'+anchor)
    s=s.replace('A small zero-reserve catch-up now uses the current cutoff rule; reserve changes are stated explicitly.',
                'The full zero-reserve catch-up uses the current cutoff rule; reserve changes are stated explicitly.')
    s=s.replace('is the primary numerical record:', 'retains the original three-policy numerical record:')
    a=s.index('The [unreserved catch-up]')
    b=s.index('### 4.3',a)
    note=(f'The [complete four-policy report]({REPORT}) adds all 54 zero-reserve policy trials '
          '(12 reused and 42 additional) to the original 162 trials. It covers every spread, capacity, repetition '
          'and timing condition with the same cutoff rule and shared traces. Removing the reserve changes mean '
          f'utilization by {gain[0]:+.2f} to {gain[1]:+.2f} percentage points per resource and full attempts by '
          f'{ratio[0]:.1f}–{ratio[1]:.1f} times relative to reserved DPDRF. '
          f"Unreserved DPDRF has higher mean utilization than resetting DRF in {h['wins_vs_reset']['one_second']}/18 "
          f"resource cells at the fast mapping and {h['wins_vs_reset']['one_minute']}/18 at the slow mapping. "
          'These are descriptive cell comparisons; paired ranges and individual trials remain available. '
          'All 54 saved-default replays, 18 independent zero-cost checks and cohort/integral checks passed. '
          'No failure occurred within the horizons. The [updated gallery]('+GALLERY+') embeds all four policies. '
          'Total-capacity utilization remains the system outcome; post-full and rolling residuals separately explain buffering.\n\n')
    s=s[:a]+note+s[b:]
    s=s.replace('the sweep, scatterplots and small unreserved catch-up are complete;',
                'the complete four-policy sweep and scatterplots are complete;')
    old='Task execution changes are treated as instantaneous and may be carried out independently of scheduling.'
    new=('Task execution changes are treated as instantaneous and may be carried out independently of scheduling. '
         'Scheduler busy is elapsed allocation computation divided by observation time; it excludes execution-side '
         'context-switch, checkpoint/restore and migration costs. Reduced allocation changes are a distinct contribution '
         'from reduced computation: retaining unaffected tasks can avoid deployment-specific state handling and execution '
         'disruption. Start/stop counts support that assessment without assuming each operation is one OS context switch.')
    s=s.replace(old,new)
    assert before==s[s.index('## 1.'):s.index('## 3.')]
    p.write_text(s)
    p=ROOT/'experiments/README.md';s=p.read_text()
    s=s.replace('The main comparison is DPDRF versus non-resetting DRF and release-all resetting DRF.',
                'The main comparison includes reserved and unreserved DPDRF, non-resetting DRF and release-all resetting DRF.')
    s=s.replace('| [Unreserved catch-up](incremental-drf-pilot/unreserved-catchup-results/README.md) | Adds zero-reserve cutoff DPDRF at spread 0.15, capacity 1×/4×, both repetitions and all timing mappings; four-policy service plots and buffer accounting. |',
                '| [Complete four-policy sweep](incremental-drf-pilot/unreserved-sweep-results/README.md) | All spreads, capacities, repetitions and timing conditions; 216 policy trials, 108 aggregate cells and four-policy service plots. |')
    s=s.replace('| [Per-user scatterplots](incremental-drf-pilot/sweep-batch-01/service-scatterplots/README.md) | Session-average and accumulated service across the sweep; equal user weights, matched completed cohorts, and zero-service users included. |',
                '| [Four-policy scatterplots](incremental-drf-pilot/unreserved-sweep-results/SCATTERPLOTS.md) | Session-average and accumulated service; matched completed cohorts, equal user weights and zero service retained. |')
    s=s.replace('![Operating-region map](incremental-drf-pilot/sweep-batch-01/utilization_regions.png)',
                '![Four-policy operating-region map](incremental-drf-pilot/unreserved-sweep-results/utilization_regions.png)')
    s=s.replace('| [Three-policy timing pilot]', '| [Initial unreserved catch-up](incremental-drf-pilot/unreserved-catchup-results/README.md) | First 12 zero-reserve trials, reused in the complete sweep. |\n| [Three-policy timing pilot]')
    p.write_text(s)
    # Earlier numerical reports retain exact findings; add one navigation notice.
    for relative in ('obsoloted-trajectories/incremental-drf/sweep-batch-01/README.md',
                     'obsoloted-trajectories/incremental-drf/unreserved-catchup-results/README.md'):
        p=ROOT/relative;s=p.read_text();line,rest=s.split('\n',1)
        note='**Later complete comparison:** [four-policy report](../unreserved-sweep-results/README.md) and [updated plots](../unreserved-sweep-results/SCATTERPLOTS.md). Original results below are retained.\n'
        p.write_text(line+'\n\n'+note+rest)
    p=ROOT/'docs/volcano-derived-model.md'
    s=p.read_text().replace('#31-three-policies-and-matched-observation','#31-policies-and-matched-observation')
    p.write_text(s)
    # Verify the assembled raw archive matches its manifest before publication.
    manifest=json.loads((OUT/'raw_archive_manifest.json').read_text())
    assert hashlib.sha256((OUT/'raw_outputs.zip').read_bytes()).hexdigest()==manifest['sha256']
    print('Updated navigation, model scope, allocation-change contribution and historical links.')


if __name__=='__main__':main()
