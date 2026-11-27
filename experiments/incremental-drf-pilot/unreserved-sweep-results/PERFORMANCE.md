# Four-policy performance details

Counts/costs average two matched 10-unit repetitions. Completed-user service and waiting use equal user weights. J is in normalized mean-session units; multiply by 1 or 60 for seconds. Starts exclude initialization; stops exclude external departures. Absolute waiting is in milliseconds.

## 1-second mean sessions

<table>
<thead><tr><th>Spread</th><th>Capacity</th><th>Policy</th><th>Full attempts</th><th>Starts / stops</th><th>Mean wait (ms)</th><th>Unserved</th><th>J p05 (%·unit)</th></tr></thead>
<tbody>
<tr><td rowspan="12">0.05</td><td rowspan="4">×1</td><td>DPDRF, 7.5% reserve</td><td>15.5</td><td>4038 / 419</td><td>0.1328</td><td>1 / 4003</td><td>0.02806</td></tr>
<tr><td>DPDRF, no reserve</td><td>253.0</td><td>4608 / 837</td><td>0.2966</td><td>2 / 4003</td><td>0.02900</td></tr>
<tr><td>Resetting DRF</td><td>1691.0</td><td>662234 / 658427</td><td>0.4003</td><td>1 / 4003</td><td>0.02817</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>4508 / 0</td><td>23.1960</td><td>94 / 4003</td><td>0.00933</td></tr>
<tr><td rowspan="4">×2</td><td>DPDRF, 7.5% reserve</td><td>14.5</td><td>7846 / 700</td><td>0.1236</td><td>1 / 4003</td><td>0.02817</td></tr>
<tr><td>DPDRF, no reserve</td><td>276.0</td><td>8730 / 1308</td><td>0.3070</td><td>1 / 4003</td><td>0.02991</td></tr>
<tr><td>Resetting DRF</td><td>1577.5</td><td>1223514 / 1216256</td><td>0.3539</td><td>1 / 4003</td><td>0.02755</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>8770 / 0</td><td>7.4069</td><td>32 / 4003</td><td>0.01337</td></tr>
<tr><td rowspan="4">×4</td><td>DPDRF, 7.5% reserve</td><td>13.0</td><td>15030 / 948</td><td>0.1072</td><td>1 / 4003</td><td>0.02742</td></tr>
<tr><td>DPDRF, no reserve</td><td>224.0</td><td>16396 / 1650</td><td>0.2646</td><td>2 / 4003</td><td>0.02875</td></tr>
<tr><td>Resetting DRF</td><td>1384.5</td><td>2138549 / 2124844</td><td>0.3057</td><td>2 / 4003</td><td>0.02517</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>16932 / 0</td><td>5.1147</td><td>24 / 4003</td><td>0.01500</td></tr>
<tr><td rowspan="12">0.15</td><td rowspan="4">×1</td><td>DPDRF, 7.5% reserve</td><td>12.5</td><td>6082 / 548</td><td>0.1282</td><td>1 / 4003</td><td>0.02911</td></tr>
<tr><td>DPDRF, no reserve</td><td>292.5</td><td>7084 / 1312</td><td>0.2735</td><td>2 / 4003</td><td>0.02974</td></tr>
<tr><td>Resetting DRF</td><td>1634.0</td><td>983809 / 978092</td><td>0.3528</td><td>1 / 4003</td><td>0.02770</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>7836 / 0</td><td>12.3005</td><td>44 / 4003</td><td>0.01257</td></tr>
<tr><td rowspan="4">×2</td><td>DPDRF, 7.5% reserve</td><td>12.5</td><td>12196 / 1012</td><td>0.1167</td><td>1 / 4003</td><td>0.02801</td></tr>
<tr><td>DPDRF, no reserve</td><td>265.5</td><td>13377 / 1738</td><td>0.2725</td><td>2 / 4003</td><td>0.02856</td></tr>
<tr><td>Resetting DRF</td><td>1471.0</td><td>1788389 / 1777350</td><td>0.3161</td><td>2 / 4003</td><td>0.02593</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>14306 / 0</td><td>5.7647</td><td>26 / 4003</td><td>0.01456</td></tr>
<tr><td rowspan="4">×4</td><td>DPDRF, 7.5% reserve</td><td>16.0</td><td>24292 / 1509</td><td>0.1075</td><td>1 / 4003</td><td>0.02672</td></tr>
<tr><td>DPDRF, no reserve</td><td>257.0</td><td>26174 / 2846</td><td>0.2696</td><td>2 / 4003</td><td>0.02864</td></tr>
<tr><td>Resetting DRF</td><td>1218.0</td><td>2974208 / 2953620</td><td>0.2691</td><td>1 / 4003</td><td>0.02415</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>26862 / 0</td><td>4.9330</td><td>24 / 4003</td><td>0.01544</td></tr>
<tr><td rowspan="12">0.25</td><td rowspan="4">×1</td><td>DPDRF, 7.5% reserve</td><td>22.5</td><td>13059 / 1480</td><td>0.1340</td><td>1 / 4003</td><td>0.02961</td></tr>
<tr><td>DPDRF, no reserve</td><td>308.5</td><td>14246 / 2442</td><td>0.3089</td><td>2 / 4003</td><td>0.03006</td></tr>
<tr><td>Resetting DRF</td><td>1453.5</td><td>1701405 / 1691120</td><td>0.3557</td><td>3 / 4003</td><td>0.02606</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>18481 / 0</td><td>8.4935</td><td>32 / 4003</td><td>0.01364</td></tr>
<tr><td rowspan="4">×2</td><td>DPDRF, 7.5% reserve</td><td>12.0</td><td>24958 / 1796</td><td>0.1246</td><td>1 / 4003</td><td>0.02840</td></tr>
<tr><td>DPDRF, no reserve</td><td>283.5</td><td>27394 / 3522</td><td>0.2776</td><td>2 / 4003</td><td>0.02963</td></tr>
<tr><td>Resetting DRF</td><td>1213.5</td><td>2912862 / 2893582</td><td>0.2915</td><td>1 / 4003</td><td>0.02381</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>30526 / 0</td><td>5.3544</td><td>25 / 4003</td><td>0.01525</td></tr>
<tr><td rowspan="4">×4</td><td>DPDRF, 7.5% reserve</td><td>20.5</td><td>51826 / 4359</td><td>0.1107</td><td>1 / 4003</td><td>0.02781</td></tr>
<tr><td>DPDRF, no reserve</td><td>241.0</td><td>53548 / 5806</td><td>0.2503</td><td>1 / 4003</td><td>0.02900</td></tr>
<tr><td>Resetting DRF</td><td>905.5</td><td>4344023 / 4312448</td><td>0.2103</td><td>1 / 4003</td><td>0.02213</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>55315 / 0</td><td>4.8484</td><td>23 / 4003</td><td>0.01621</td></tr>
</tbody>
</table>

## 60-second mean sessions

<table>
<thead><tr><th>Spread</th><th>Capacity</th><th>Policy</th><th>Full attempts</th><th>Starts / stops</th><th>Mean wait (ms)</th><th>Unserved</th><th>J p05 (%·unit)</th></tr></thead>
<tbody>
<tr><td rowspan="12">0.05</td><td rowspan="4">×1</td><td>DPDRF, 7.5% reserve</td><td>15.5</td><td>4038 / 419</td><td>0.1312</td><td>0 / 4003</td><td>0.02812</td></tr>
<tr><td>DPDRF, no reserve</td><td>252.0</td><td>4600 / 830</td><td>0.2741</td><td>0 / 4003</td><td>0.02900</td></tr>
<tr><td>Resetting DRF</td><td>1987.0</td><td>777544 / 773596</td><td>0.3988</td><td>0 / 4003</td><td>0.02980</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>4502 / 0</td><td>1364.7430</td><td>89 / 4003</td><td>0.00905</td></tr>
<tr><td rowspan="4">×2</td><td>DPDRF, 7.5% reserve</td><td>16.0</td><td>7927 / 762</td><td>0.1234</td><td>0 / 4003</td><td>0.02872</td></tr>
<tr><td>DPDRF, no reserve</td><td>274.0</td><td>8703 / 1284</td><td>0.2807</td><td>0 / 4003</td><td>0.03027</td></tr>
<tr><td>Resetting DRF</td><td>1985.5</td><td>1538223 / 1530449</td><td>0.4485</td><td>0 / 4003</td><td>0.03022</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>8784 / 0</td><td>442.7894</td><td>32 / 4003</td><td>0.01350</td></tr>
<tr><td rowspan="4">×4</td><td>DPDRF, 7.5% reserve</td><td>14.5</td><td>15184 / 1045</td><td>0.1076</td><td>0 / 4003</td><td>0.02667</td></tr>
<tr><td>DPDRF, no reserve</td><td>247.0</td><td>16586 / 1812</td><td>0.2544</td><td>0 / 4003</td><td>0.02885</td></tr>
<tr><td>Resetting DRF</td><td>1977.0</td><td>3048572 / 3033135</td><td>0.3898</td><td>0 / 4003</td><td>0.02945</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>16958 / 0</td><td>305.4255</td><td>23 / 4003</td><td>0.01532</td></tr>
<tr><td rowspan="12">0.15</td><td rowspan="4">×1</td><td>DPDRF, 7.5% reserve</td><td>12.5</td><td>6082 / 549</td><td>0.1277</td><td>0 / 4003</td><td>0.02911</td></tr>
<tr><td>DPDRF, no reserve</td><td>288.0</td><td>7086 / 1308</td><td>0.2528</td><td>0 / 4003</td><td>0.02997</td></tr>
<tr><td>Resetting DRF</td><td>1987.0</td><td>1195301 / 1189292</td><td>0.3787</td><td>0 / 4003</td><td>0.02973</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>7844 / 0</td><td>722.9293</td><td>45 / 4003</td><td>0.01340</td></tr>
<tr><td rowspan="4">×2</td><td>DPDRF, 7.5% reserve</td><td>12.5</td><td>12193 / 1010</td><td>0.1156</td><td>0 / 4003</td><td>0.02801</td></tr>
<tr><td>DPDRF, no reserve</td><td>275.5</td><td>13470 / 1814</td><td>0.2591</td><td>0 / 4003</td><td>0.02893</td></tr>
<tr><td>Resetting DRF</td><td>1981.5</td><td>2406228 / 2394110</td><td>0.6640</td><td>0 / 4003</td><td>0.02927</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>14366 / 0</td><td>347.7832</td><td>27 / 4003</td><td>0.01448</td></tr>
<tr><td rowspan="4">×4</td><td>DPDRF, 7.5% reserve</td><td>16.0</td><td>24293 / 1510</td><td>0.1070</td><td>0 / 4003</td><td>0.02672</td></tr>
<tr><td>DPDRF, no reserve</td><td>293.5</td><td>26677 / 3280</td><td>0.2701</td><td>0 / 4003</td><td>0.02899</td></tr>
<tr><td>Resetting DRF</td><td>1970.0</td><td>4804578 / 4780346</td><td>0.4276</td><td>0 / 4003</td><td>0.02969</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>26969 / 0</td><td>296.8939</td><td>24 / 4003</td><td>0.01548</td></tr>
<tr><td rowspan="12">0.25</td><td rowspan="4">×1</td><td>DPDRF, 7.5% reserve</td><td>22.0</td><td>13009 / 1448</td><td>0.1332</td><td>0 / 4003</td><td>0.03029</td></tr>
<tr><td>DPDRF, no reserve</td><td>316.0</td><td>14376 / 2574</td><td>0.2892</td><td>0 / 4003</td><td>0.03051</td></tr>
<tr><td>Resetting DRF</td><td>1979.5</td><td>2372708 / 2361101</td><td>0.4151</td><td>0 / 4003</td><td>0.02872</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>18574 / 0</td><td>503.2377</td><td>29 / 4003</td><td>0.01378</td></tr>
<tr><td rowspan="4">×2</td><td>DPDRF, 7.5% reserve</td><td>12.0</td><td>24955 / 1796</td><td>0.1240</td><td>0 / 4003</td><td>0.02841</td></tr>
<tr><td>DPDRF, no reserve</td><td>288.0</td><td>27642 / 3760</td><td>0.2563</td><td>0 / 4003</td><td>0.03016</td></tr>
<tr><td>Resetting DRF</td><td>1970.5</td><td>4912032 / 4887874</td><td>0.4336</td><td>0 / 4003</td><td>0.02868</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>30716 / 0</td><td>322.3324</td><td>24 / 4003</td><td>0.01549</td></tr>
<tr><td rowspan="4">×4</td><td>DPDRF, 7.5% reserve</td><td>20.5</td><td>51671 / 4348</td><td>0.1096</td><td>0 / 4003</td><td>0.02781</td></tr>
<tr><td>DPDRF, no reserve</td><td>238.0</td><td>53449 / 5714</td><td>0.2310</td><td>0 / 4003</td><td>0.02900</td></tr>
<tr><td>Resetting DRF</td><td>1952.0</td><td>9918887 / 9869904</td><td>0.5276</td><td>0 / 4003</td><td>0.03000</td></tr>
<tr><td>Non-resetting DRF</td><td>0.0</td><td>55498 / 0</td><td>291.9280</td><td>23 / 4003</td><td>0.01631</td></tr>
</tbody>
</table>

## Buffer accounting

Post-full residual references are held over the following interval and exclude startup before the first completion; rolling residuals include the full window.

<table>
<thead><tr><th>Spread</th><th>Capacity</th><th>Timing</th><th>Policy</th><th>Post-full residual R1/R2</th><th>Rolling residual R1/R2</th></tr></thead>
<tbody>
<tr><td rowspan="12">0.05</td><td rowspan="4">×1</td><td rowspan="2">one_second</td><td>DPDRF, 7.5% reserve</td><td>11.60% / 8.58%</td><td>11.64% / 9.38%</td></tr>
<tr><td>DPDRF, no reserve</td><td>5.40% / 2.31%</td><td>7.99% / 5.23%</td></tr>
<tr><td rowspan="2">one_minute</td><td>DPDRF, 7.5% reserve</td><td>11.51% / 8.46%</td><td>11.64% / 9.38%</td></tr>
<tr><td>DPDRF, no reserve</td><td>5.17% / 2.16%</td><td>7.97% / 5.23%</td></tr>
<tr><td rowspan="4">×2</td><td rowspan="2">one_second</td><td>DPDRF, 7.5% reserve</td><td>11.54% / 10.33%</td><td>11.72% / 10.30%</td></tr>
<tr><td>DPDRF, no reserve</td><td>5.43% / 3.30%</td><td>8.04% / 6.34%</td></tr>
<tr><td rowspan="2">one_minute</td><td>DPDRF, 7.5% reserve</td><td>11.37% / 10.03%</td><td>11.64% / 10.24%</td></tr>
<tr><td>DPDRF, no reserve</td><td>5.16% / 3.17%</td><td>8.08% / 6.39%</td></tr>
<tr><td rowspan="4">×4</td><td rowspan="2">one_second</td><td>DPDRF, 7.5% reserve</td><td>10.97% / 9.86%</td><td>12.84% / 11.39%</td></tr>
<tr><td>DPDRF, no reserve</td><td>5.47% / 3.83%</td><td>8.67% / 7.03%</td></tr>
<tr><td rowspan="2">one_minute</td><td>DPDRF, 7.5% reserve</td><td>10.86% / 9.53%</td><td>12.50% / 11.06%</td></tr>
<tr><td>DPDRF, no reserve</td><td>5.16% / 3.58%</td><td>8.53% / 6.91%</td></tr>
<tr><td rowspan="12">0.15</td><td rowspan="4">×1</td><td rowspan="2">one_second</td><td>DPDRF, 7.5% reserve</td><td>15.02% / 8.81%</td><td>14.88% / 9.88%</td></tr>
<tr><td>DPDRF, no reserve</td><td>7.98% / 2.51%</td><td>10.53% / 5.52%</td></tr>
<tr><td rowspan="2">one_minute</td><td>DPDRF, 7.5% reserve</td><td>14.97% / 8.75%</td><td>14.88% / 9.88%</td></tr>
<tr><td>DPDRF, no reserve</td><td>7.74% / 2.26%</td><td>10.48% / 5.47%</td></tr>
<tr><td rowspan="4">×2</td><td rowspan="2">one_second</td><td>DPDRF, 7.5% reserve</td><td>14.24% / 9.59%</td><td>14.30% / 9.56%</td></tr>
<tr><td>DPDRF, no reserve</td><td>7.57% / 2.22%</td><td>10.55% / 5.51%</td></tr>
<tr><td rowspan="2">one_minute</td><td>DPDRF, 7.5% reserve</td><td>14.23% / 9.55%</td><td>14.31% / 9.57%</td></tr>
<tr><td>DPDRF, no reserve</td><td>7.37% / 1.99%</td><td>10.39% / 5.33%</td></tr>
<tr><td rowspan="4">×4</td><td rowspan="2">one_second</td><td>DPDRF, 7.5% reserve</td><td>12.48% / 7.07%</td><td>13.52% / 8.88%</td></tr>
<tr><td>DPDRF, no reserve</td><td>7.69% / 2.52%</td><td>10.61% / 5.60%</td></tr>
<tr><td rowspan="2">one_minute</td><td>DPDRF, 7.5% reserve</td><td>12.37% / 7.02%</td><td>13.52% / 8.87%</td></tr>
<tr><td>DPDRF, no reserve</td><td>7.44% / 2.28%</td><td>10.29% / 5.28%</td></tr>
<tr><td rowspan="12">0.25</td><td rowspan="4">×1</td><td rowspan="2">one_second</td><td>DPDRF, 7.5% reserve</td><td>11.26% / 12.40%</td><td>12.16% / 11.94%</td></tr>
<tr><td>DPDRF, no reserve</td><td>4.80% / 5.03%</td><td>7.21% / 7.05%</td></tr>
<tr><td rowspan="2">one_minute</td><td>DPDRF, 7.5% reserve</td><td>11.15% / 12.34%</td><td>12.32% / 12.12%</td></tr>
<tr><td>DPDRF, no reserve</td><td>4.54% / 4.77%</td><td>7.15% / 6.99%</td></tr>
<tr><td rowspan="4">×2</td><td rowspan="2">one_second</td><td>DPDRF, 7.5% reserve</td><td>10.97% / 11.89%</td><td>11.60% / 11.45%</td></tr>
<tr><td>DPDRF, no reserve</td><td>4.70% / 4.64%</td><td>7.37% / 7.13%</td></tr>
<tr><td rowspan="2">one_minute</td><td>DPDRF, 7.5% reserve</td><td>10.69% / 11.61%</td><td>11.59% / 11.44%</td></tr>
<tr><td>DPDRF, no reserve</td><td>4.39% / 4.37%</td><td>7.30% / 7.06%</td></tr>
<tr><td rowspan="4">×4</td><td rowspan="2">one_second</td><td>DPDRF, 7.5% reserve</td><td>8.59% / 8.92%</td><td>10.84% / 10.72%</td></tr>
<tr><td>DPDRF, no reserve</td><td>4.77% / 4.66%</td><td>7.76% / 7.61%</td></tr>
<tr><td rowspan="2">one_minute</td><td>DPDRF, 7.5% reserve</td><td>8.51% / 8.91%</td><td>10.97% / 10.86%</td></tr>
<tr><td>DPDRF, no reserve</td><td>4.50% / 4.34%</td><td>7.71% / 7.56%</td></tr>
</tbody>
</table>

