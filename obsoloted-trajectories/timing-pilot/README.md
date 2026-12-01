# Superseded timing pilots

Both pilot result sets were archived because the experiment's demand selection rule changed. These runs used the earlier rule: after drawing the maximum coordinate `ell`, the generator drew the other coordinate uniformly from the integers `0` through `ell - 1`. This excluded demand vectors with equal coordinates.

The revised generator draws the other coordinate from `0` through `ell`, so equal coordinates can occur for both initial users and later arrivals. The maximum is still `ell`. See [the generator change](https://github.com/serdarmetin/Dynamic-Precomputed-Dominant-Resource-Fairness/commit/0c49effb266b2946d226c694dbdfe36b1d82d0ce).

These files document the earlier pilots. Replacement experiments will use workloads generated under the revised rule.
