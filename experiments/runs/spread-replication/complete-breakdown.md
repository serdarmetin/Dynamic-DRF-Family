# Complete results breakdown

Values are arithmetic means. Capacity comparisons pool 60 matched workloads across three spreads. Each spread-specific cell contains 20 workload blocks. Wait is mean first-service wait among served completed newcomers. Stops exclude ordinary departures.

## 1× capacity

| Policy | R1 (%) | R2 (%) | Wait (μs) | Stops | Time (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| RDDRF | 97.44 | 96.66 | 2.79 | 7,979.4 | 27.42 |
| CDDRF | 97.45 | 96.76 | 1.90 | 3,318.4 | 17.64 |
| PDDRF (0%) | 94.44 | 93.78 | 12.52 | 1,319.5 | 25.18 |
| PDDRF (2%) | 93.37 | 92.72 | 2.70 | 915.1 | 5.68 |

| Policy | Time 0.05 (ms) | Time 0.15 (ms) | Time 0.25 (ms) | Stops 0.05 | Stops 0.15 | Stops 0.25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| RDDRF | 16.83 | 25.48 | 39.94 | 3,728.8 | 6,412.1 | 13,797.4 |
| CDDRF | 15.38 | 18.25 | 19.29 | 3,451.6 | 3,407.2 | 3,096.4 |
| PDDRF (0%) | 23.11 | 25.24 | 27.19 | 758.8 | 1,119.5 | 2,080.3 |
| PDDRF (2%) | 5.36 | 5.35 | 6.34 | 494.4 | 747.1 | 1,503.7 |

## 2× capacity

| Policy | R1 (%) | R2 (%) | Wait (μs) | Stops | Time (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| RDDRF | 97.53 | 96.81 | 2.91 | 15,415.2 | 51.04 |
| CDDRF | 97.54 | 96.90 | 2.00 | 7,219.0 | 31.44 |
| PDDRF (0%) | 93.94 | 93.27 | 12.00 | 1,776.3 | 24.09 |
| PDDRF (2%) | 92.76 | 92.13 | 2.38 | 1,318.1 | 5.10 |

| Policy | Time 0.05 (ms) | Time 0.15 (ms) | Time 0.25 (ms) | Stops 0.05 | Stops 0.15 | Stops 0.25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| RDDRF | 30.93 | 46.11 | 76.10 | 7,706.4 | 12,508.9 | 26,030.5 |
| CDDRF | 29.01 | 30.96 | 34.37 | 6,856.7 | 7,505.1 | 7,295.2 |
| PDDRF (0%) | 22.82 | 23.15 | 26.30 | 1,025.8 | 1,400.2 | 2,902.9 |
| PDDRF (2%) | 5.41 | 4.73 | 5.16 | 755.3 | 1,124.3 | 2,074.6 |

## 4× capacity

| Policy | R1 (%) | R2 (%) | Wait (μs) | Stops | Time (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| RDDRF | 97.55 | 96.86 | 3.08 | 30,801.4 | 101.50 |
| CDDRF | 97.56 | 96.91 | 2.11 | 15,734.5 | 61.04 |
| PDDRF (0%) | 93.41 | 92.77 | 11.70 | 2,851.5 | 23.60 |
| PDDRF (2%) | 92.28 | 91.64 | 2.04 | 2,097.6 | 4.52 |

| Policy | Time 0.05 (ms) | Time 0.15 (ms) | Time 0.25 (ms) | Stops 0.05 | Stops 0.15 | Stops 0.25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| RDDRF | 58.39 | 92.77 | 153.33 | 15,512.5 | 24,933.5 | 51,958.3 |
| CDDRF | 50.18 | 62.60 | 70.33 | 13,631.0 | 16,604.8 | 16,967.6 |
| PDDRF (0%) | 22.52 | 23.80 | 24.48 | 1,521.2 | 2,310.2 | 4,723.0 |
| PDDRF (2%) | 4.46 | 4.47 | 4.63 | 1,181.0 | 1,811.4 | 3,300.3 |

## Reserve sensitivity at base capacity

| Reserve | R1 (%) | R2 (%) | Time (ms) | Stops |
| --- | ---: | ---: | ---: | ---: |
| 0% | 94.44 | 93.78 | 25.18 | 1,319.5 |
| 2% | 93.37 | 92.72 | 5.68 | 915.1 |
| 4% | 92.32 | 91.69 | 3.46 | 807.6 |
| 7.5% | 90.67 | 90.02 | 1.98 | 739.3 |

[Machine-readable estimates and paired tests](analysis.json) · [Run data and methods](README.md)
