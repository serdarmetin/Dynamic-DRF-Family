# Service by duration type

> **Superseded experimental trajectory.** Retained for the history of a backtracked experimental design, not as current evidence. See the [archive overview](../README.md) and [current roadmap](../../docs/archive/ROADMAP.md). The original report follows; historical conclusions and status statements are dated records.

Completed sessions arriving at time ≥10, pooled over two repetitions with equal user weights. Zero service is retained. Censored sessions arrived in the same window but had not departed at the matched endpoint. J uses normalized mean-session time units; multiply by 1 or 60 for seconds. Baseline type labels do not affect duration.

## one_second

<table>
<thead><tr><th>Capacity</th><th>Durations</th><th>Policy</th><th>Type</th><th>Completed</th><th>Censored</th><th>Unserved</th><th>Mean average share</th><th>Average-share p05</th><th>J p05 (%·unit)</th></tr></thead>
<tbody>
<tr><td rowspan="16">×1</td><td rowspan="8">exponential</td><td rowspan="2">DPDRF, 7.5% reserve</td><td>short</td><td>12568</td><td>360</td><td>0</td><td>0.5972%</td><td>0.4612%</td><td>0.02812</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>0</td><td>0.5996%</td><td>0.4648%</td><td>0.02718</td></tr>
<tr><td rowspan="2">DPDRF, no reserve</td><td>short</td><td>12568</td><td>360</td><td>0</td><td>0.6234%</td><td>0.4985%</td><td>0.02924</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>1</td><td>0.6232%</td><td>0.4988%</td><td>0.02962</td></tr>
<tr><td rowspan="2">Resetting DRF</td><td>short</td><td>12568</td><td>360</td><td>2</td><td>0.6098%</td><td>0.4949%</td><td>0.02765</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>1</td><td>0.6070%</td><td>0.4914%</td><td>0.02673</td></tr>
<tr><td rowspan="2">Non-resetting DRF</td><td>short</td><td>12568</td><td>360</td><td>203</td><td>0.5766%</td><td>0.1848%</td><td>0.01002</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>50</td><td>0.5799%</td><td>0.1872%</td><td>0.01025</td></tr>
<tr><td rowspan="8">mixture</td><td rowspan="2">DPDRF, 7.5% reserve</td><td>short</td><td>12792</td><td>136</td><td>0</td><td>0.6318%</td><td>0.4817%</td><td>0.01080</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>0</td><td>0.5972%</td><td>0.4727%</td><td>0.09418</td></tr>
<tr><td rowspan="2">DPDRF, no reserve</td><td>short</td><td>12792</td><td>136</td><td>3</td><td>0.6393%</td><td>0.4979%</td><td>0.01103</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>0</td><td>0.6249%</td><td>0.5103%</td><td>0.09828</td></tr>
<tr><td rowspan="2">Resetting DRF</td><td>short</td><td>12792</td><td>136</td><td>14</td><td>0.6063%</td><td>0.4722%</td><td>0.00973</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>2</td><td>0.6127%</td><td>0.5030%</td><td>0.09010</td></tr>
<tr><td rowspan="2">Non-resetting DRF</td><td>short</td><td>12792</td><td>136</td><td>1727</td><td>0.2853%</td><td>0.0000%</td><td>0.00000</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>62</td><td>0.6173%</td><td>0.1592%</td><td>0.02432</td></tr>
<tr><td rowspan="16">×4</td><td rowspan="8">exponential</td><td rowspan="2">DPDRF, 7.5% reserve</td><td>short</td><td>12568</td><td>360</td><td>0</td><td>0.5807%</td><td>0.5129%</td><td>0.02702</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>0</td><td>0.5803%</td><td>0.5089%</td><td>0.02558</td></tr>
<tr><td rowspan="2">DPDRF, no reserve</td><td>short</td><td>12568</td><td>360</td><td>0</td><td>0.6121%</td><td>0.5407%</td><td>0.02904</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>0</td><td>0.6113%</td><td>0.5424%</td><td>0.02670</td></tr>
<tr><td rowspan="2">Resetting DRF</td><td>short</td><td>12568</td><td>360</td><td>2</td><td>0.5331%</td><td>0.4673%</td><td>0.02412</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>3</td><td>0.5312%</td><td>0.4661%</td><td>0.02327</td></tr>
<tr><td rowspan="2">Non-resetting DRF</td><td>short</td><td>12568</td><td>360</td><td>64</td><td>0.5826%</td><td>0.2826%</td><td>0.01472</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>17</td><td>0.5885%</td><td>0.2771%</td><td>0.01406</td></tr>
<tr><td rowspan="8">mixture</td><td rowspan="2">DPDRF, 7.5% reserve</td><td>short</td><td>12792</td><td>136</td><td>1</td><td>0.5911%</td><td>0.5004%</td><td>0.00990</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>0</td><td>0.5888%</td><td>0.5123%</td><td>0.08774</td></tr>
<tr><td rowspan="2">DPDRF, no reserve</td><td>short</td><td>12792</td><td>136</td><td>3</td><td>0.6226%</td><td>0.5233%</td><td>0.01061</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>0</td><td>0.6160%</td><td>0.5390%</td><td>0.09154</td></tr>
<tr><td rowspan="2">Resetting DRF</td><td>short</td><td>12792</td><td>136</td><td>12</td><td>0.5303%</td><td>0.4402%</td><td>0.00853</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>0</td><td>0.5373%</td><td>0.4694%</td><td>0.08084</td></tr>
<tr><td rowspan="2">Non-resetting DRF</td><td>short</td><td>12792</td><td>136</td><td>234</td><td>0.3610%</td><td>0.0741%</td><td>0.00172</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>6</td><td>0.6038%</td><td>0.1807%</td><td>0.04146</td></tr>
</tbody>
</table>

## one_minute

<table>
<thead><tr><th>Capacity</th><th>Durations</th><th>Policy</th><th>Type</th><th>Completed</th><th>Censored</th><th>Unserved</th><th>Mean average share</th><th>Average-share p05</th><th>J p05 (%·unit)</th></tr></thead>
<tbody>
<tr><td rowspan="16">×1</td><td rowspan="8">exponential</td><td rowspan="2">DPDRF, 7.5% reserve</td><td>short</td><td>12568</td><td>360</td><td>0</td><td>0.5997%</td><td>0.4714%</td><td>0.02850</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>0</td><td>0.5977%</td><td>0.4697%</td><td>0.02645</td></tr>
<tr><td rowspan="2">DPDRF, no reserve</td><td>short</td><td>12568</td><td>360</td><td>0</td><td>0.6238%</td><td>0.5004%</td><td>0.02935</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>0</td><td>0.6237%</td><td>0.4999%</td><td>0.02960</td></tr>
<tr><td rowspan="2">Resetting DRF</td><td>short</td><td>12568</td><td>360</td><td>0</td><td>0.6477%</td><td>0.5265%</td><td>0.02960</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>0</td><td>0.6448%</td><td>0.5220%</td><td>0.02936</td></tr>
<tr><td rowspan="2">Non-resetting DRF</td><td>short</td><td>12568</td><td>360</td><td>197</td><td>0.5796%</td><td>0.1863%</td><td>0.00998</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>47</td><td>0.5807%</td><td>0.1886%</td><td>0.00934</td></tr>
<tr><td rowspan="8">mixture</td><td rowspan="2">DPDRF, 7.5% reserve</td><td>short</td><td>12792</td><td>136</td><td>0</td><td>0.6369%</td><td>0.4825%</td><td>0.01091</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>0</td><td>0.5987%</td><td>0.4730%</td><td>0.09446</td></tr>
<tr><td rowspan="2">DPDRF, no reserve</td><td>short</td><td>12792</td><td>136</td><td>0</td><td>0.6401%</td><td>0.5009%</td><td>0.01103</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>0</td><td>0.6241%</td><td>0.5102%</td><td>0.09574</td></tr>
<tr><td rowspan="2">Resetting DRF</td><td>short</td><td>12792</td><td>136</td><td>0</td><td>0.6492%</td><td>0.5103%</td><td>0.01086</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>0</td><td>0.6481%</td><td>0.5323%</td><td>0.09682</td></tr>
<tr><td rowspan="2">Non-resetting DRF</td><td>short</td><td>12792</td><td>136</td><td>1720</td><td>0.2903%</td><td>0.0000%</td><td>0.00000</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>58</td><td>0.6218%</td><td>0.1588%</td><td>0.02468</td></tr>
<tr><td rowspan="16">×4</td><td rowspan="8">exponential</td><td rowspan="2">DPDRF, 7.5% reserve</td><td>short</td><td>12568</td><td>360</td><td>0</td><td>0.5809%</td><td>0.5129%</td><td>0.02703</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>0</td><td>0.5805%</td><td>0.5089%</td><td>0.02558</td></tr>
<tr><td rowspan="2">DPDRF, no reserve</td><td>short</td><td>12568</td><td>360</td><td>0</td><td>0.6128%</td><td>0.5419%</td><td>0.02913</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>0</td><td>0.6120%</td><td>0.5434%</td><td>0.02721</td></tr>
<tr><td rowspan="2">Resetting DRF</td><td>short</td><td>12568</td><td>360</td><td>0</td><td>0.6410%</td><td>0.5712%</td><td>0.02975</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>0</td><td>0.6382%</td><td>0.5712%</td><td>0.02740</td></tr>
<tr><td rowspan="2">Non-resetting DRF</td><td>short</td><td>12568</td><td>360</td><td>64</td><td>0.5826%</td><td>0.2791%</td><td>0.01456</td></tr>
<tr><td>long</td><td>3108</td><td>95</td><td>18</td><td>0.5894%</td><td>0.2738%</td><td>0.01430</td></tr>
<tr><td rowspan="8">mixture</td><td rowspan="2">DPDRF, 7.5% reserve</td><td>short</td><td>12792</td><td>136</td><td>0</td><td>0.5931%</td><td>0.4999%</td><td>0.00993</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>0</td><td>0.5910%</td><td>0.5114%</td><td>0.08774</td></tr>
<tr><td rowspan="2">DPDRF, no reserve</td><td>short</td><td>12792</td><td>136</td><td>0</td><td>0.6247%</td><td>0.5262%</td><td>0.01066</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>0</td><td>0.6172%</td><td>0.5406%</td><td>0.09381</td></tr>
<tr><td rowspan="2">Resetting DRF</td><td>short</td><td>12792</td><td>136</td><td>0</td><td>0.6437%</td><td>0.5476%</td><td>0.01083</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>0</td><td>0.6417%</td><td>0.5641%</td><td>0.09553</td></tr>
<tr><td rowspan="2">Non-resetting DRF</td><td>short</td><td>12792</td><td>136</td><td>238</td><td>0.3614%</td><td>0.0743%</td><td>0.00167</td></tr>
<tr><td>long</td><td>2907</td><td>296</td><td>6</td><td>0.6041%</td><td>0.1763%</td><td>0.03995</td></tr>
</tbody>
</table>

