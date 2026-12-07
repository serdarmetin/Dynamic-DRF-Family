# Complete results breakdown

Values are arithmetic means. Capacity comparisons pool 60 matched workloads across three spreads. Each spread-specific cell contains 20 workload blocks. Wait is mean first-service wait among served completed newcomers. Stops exclude ordinary departures.

## 1× capacity

| Policy | R1 (%) | R2 (%) | Wait (μs) | Stops | Time (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| RDDRF | 97.44 | 96.66 | 2.87 | 7,977.6 | 27.27 |
| CDDRF | 97.45 | 96.76 | 1.93 | 3,318.6 | 17.05 |
| PDDRF (0%) | 94.44 | 93.78 | 13.28 | 1,318.9 | 26.56 |
| PDDRF (2%) | 93.38 | 92.73 | 2.84 | 915.2 | 5.91 |

| Policy | Time 0.05 (ms) | Time 0.15 (ms) | Time 0.25 (ms) | Stops 0.05 | Stops 0.15 | Stops 0.25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| RDDRF | 16.20 | 25.67 | 39.95 | 3,728.7 | 6,411.9 | 13,792.4 |
| CDDRF | 15.31 | 17.42 | 18.42 | 3,451.8 | 3,406.7 | 3,097.3 |
| PDDRF (0%) | 23.73 | 25.38 | 30.56 | 758.7 | 1,119.5 | 2,078.4 |
| PDDRF (2%) | 5.59 | 5.52 | 6.62 | 495.9 | 746.6 | 1,503.0 |

## 2× capacity

| Policy | R1 (%) | R2 (%) | Wait (μs) | Stops | Time (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| RDDRF | 97.53 | 96.81 | 4.04 | 15,408.0 | 53.72 |
| CDDRF | 97.54 | 96.90 | 1.94 | 7,220.0 | 30.42 |
| PDDRF (0%) | 93.94 | 93.27 | 12.47 | 1,777.2 | 24.92 |
| PDDRF (2%) | 92.76 | 92.13 | 2.33 | 1,317.7 | 4.99 |

| Policy | Time 0.05 (ms) | Time 0.15 (ms) | Time 0.25 (ms) | Stops 0.05 | Stops 0.15 | Stops 0.25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| RDDRF | 33.15 | 51.39 | 76.63 | 7,705.9 | 12,506.1 | 26,011.9 |
| CDDRF | 27.66 | 29.79 | 33.80 | 6,856.9 | 7,506.7 | 7,296.3 |
| PDDRF (0%) | 24.72 | 23.24 | 26.80 | 1,026.8 | 1,401.0 | 2,903.9 |
| PDDRF (2%) | 5.17 | 4.68 | 5.13 | 759.1 | 1,114.8 | 2,079.1 |

## 4× capacity

| Policy | R1 (%) | R2 (%) | Wait (μs) | Stops | Time (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| RDDRF | 97.55 | 96.86 | 3.63 | 30,776.8 | 105.98 |
| CDDRF | 97.56 | 96.91 | 2.50 | 15,731.6 | 62.26 |
| PDDRF (0%) | 93.42 | 92.77 | 11.72 | 2,851.2 | 23.74 |
| PDDRF (2%) | 92.28 | 91.64 | 2.24 | 2,144.6 | 4.75 |

| Policy | Time 0.05 (ms) | Time 0.15 (ms) | Time 0.25 (ms) | Stops 0.05 | Stops 0.15 | Stops 0.25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| RDDRF | 60.37 | 94.94 | 162.62 | 15,512.3 | 24,923.8 | 51,894.4 |
| CDDRF | 52.08 | 63.44 | 71.28 | 13,628.1 | 16,602.7 | 16,964.1 |
| PDDRF (0%) | 23.25 | 23.56 | 24.42 | 1,521.3 | 2,310.2 | 4,722.1 |
| PDDRF (2%) | 4.94 | 4.67 | 4.64 | 1,180.2 | 1,812.2 | 3,441.4 |

## Reserve sensitivity at base capacity

| Reserve | R1 (%) | R2 (%) | Time (ms) | Stops |
| --- | ---: | ---: | ---: | ---: |
| 0% | 94.44 | 93.78 | 26.56 | 1,318.9 |
| 2% | 93.38 | 92.73 | 5.91 | 915.2 |
| 4% | 92.27 | 91.64 | 3.28 | 808.1 |
| 7.5% | 90.65 | 90.00 | 1.99 | 745.5 |

[Machine-readable estimates and paired tests](analysis.json) · [Run data and methods](README.md)
