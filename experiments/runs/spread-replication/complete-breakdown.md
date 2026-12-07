# Complete results breakdown

Values are arithmetic means. Capacity comparisons pool 60 matched workloads across three spreads. Each spread-specific cell contains 20 workload blocks. Wait is mean first-service wait among served completed newcomers. Stops exclude ordinary departures.

## 1× capacity

| Policy | R1 (%) | R2 (%) | Wait (μs) | Stops | Time (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| CDDRF | 97.45 | 96.76 | 4.54 | 3,316.6 | 17.24 |
| RDDRF | 97.44 | 96.66 | 6.35 | 7,975.9 | 29.55 |
| PDDRF (0%) | 94.44 | 93.78 | 12.75 | 1,319.6 | 25.78 |
| PDDRF (2%) | 93.39 | 92.73 | 2.85 | 918.6 | 5.96 |

| Policy | Time 0.05 (ms) | Time 0.15 (ms) | Time 0.25 (ms) | Stops 0.05 | Stops 0.15 | Stops 0.25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CDDRF | 15.85 | 17.30 | 18.57 | 3,449.4 | 3,405.4 | 3,094.9 |
| RDDRF | 18.93 | 25.19 | 44.52 | 3,728.2 | 6,412.9 | 13,786.7 |
| PDDRF (0%) | 23.69 | 25.43 | 28.23 | 759.0 | 1,119.8 | 2,080.0 |
| PDDRF (2%) | 5.80 | 5.50 | 6.57 | 500.2 | 748.9 | 1,506.7 |

## 2× capacity

| Policy | R1 (%) | R2 (%) | Wait (μs) | Stops | Time (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| CDDRF | 97.54 | 96.90 | 8.63 | 7,207.6 | 31.08 |
| RDDRF | 97.53 | 96.81 | 3.04 | 15,412.5 | 52.99 |
| PDDRF (0%) | 93.94 | 93.27 | 12.38 | 1,776.9 | 24.90 |
| PDDRF (2%) | 92.76 | 92.13 | 2.46 | 1,320.9 | 5.30 |

| Policy | Time 0.05 (ms) | Time 0.15 (ms) | Time 0.25 (ms) | Stops 0.05 | Stops 0.15 | Stops 0.25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CDDRF | 27.65 | 31.08 | 34.52 | 6,845.0 | 7,494.5 | 7,283.5 |
| RDDRF | 31.52 | 49.52 | 77.93 | 7,707.7 | 12,508.1 | 26,021.7 |
| PDDRF (0%) | 23.75 | 24.92 | 26.04 | 1,025.9 | 1,401.7 | 2,903.1 |
| PDDRF (2%) | 5.19 | 5.46 | 5.25 | 764.0 | 1,125.7 | 2,073.0 |

## 4× capacity

| Policy | R1 (%) | R2 (%) | Wait (μs) | Stops | Time (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| CDDRF | 97.56 | 96.91 | 7.17 | 15,666.8 | 63.84 |
| RDDRF | 97.55 | 96.86 | 3.62 | 30,785.5 | 106.69 |
| PDDRF (0%) | 93.41 | 92.77 | 12.26 | 2,853.7 | 24.65 |
| PDDRF (2%) | 92.27 | 91.64 | 2.17 | 2,142.9 | 4.66 |

| Policy | Time 0.05 (ms) | Time 0.15 (ms) | Time 0.25 (ms) | Stops 0.05 | Stops 0.15 | Stops 0.25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CDDRF | 53.14 | 64.24 | 74.14 | 13,587.6 | 16,532.0 | 16,880.8 |
| RDDRF | 62.15 | 94.92 | 163.00 | 15,512.5 | 24,930.1 | 51,914.0 |
| PDDRF (0%) | 22.94 | 24.87 | 26.15 | 1,520.3 | 2,311.6 | 4,729.2 |
| PDDRF (2%) | 4.73 | 4.52 | 4.72 | 1,180.6 | 1,812.5 | 3,435.6 |

## Reserve sensitivity at base capacity

| Reserve | R1 (%) | R2 (%) | Time (ms) | Stops |
| --- | ---: | ---: | ---: | ---: |
| 0% | 94.44 | 93.78 | 25.78 | 1,319.6 |
| 2% | 93.39 | 92.73 | 5.96 | 918.5 |
| 4% | 92.29 | 91.66 | 3.41 | 804.5 |
| 7.5% | 90.66 | 90.02 | 2.07 | 742.8 |

[Machine-readable estimates and paired tests](analysis.json) · [Run data and methods](README.md)
