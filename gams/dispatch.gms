$if not set result $set result dispatch.csv

* Independent LP formulation of the four-hour synthetic example.
Set t / t1*t4 /;
Parameter price(t) / t1 35, t2 90, t3 45, t4 70 /
          demand(t) / t1 1.2, t2 1.8, t3 1.4, t4 1.6 /;
Scalars target / 300 /, capacity / 6 /, hp_capacity / 2 /
        energy / 52 /, hhv / 39.4 /, fraction / 0.8 /
        cop / 3 /, backup_price / 90 /, duration / 1 /;

Positive Variables power(t), heat(t), backup(t);
Variable cost;
Equations objective, hydrogen, heat_balance(t), source_limit(t);
objective.. cost =e= duration * sum(t, price(t) * (power(t) + heat(t) / cop)
                                          + backup_price * backup(t));
hydrogen.. sum(t, 1000 * duration * power(t) / energy) =e= target;
heat_balance(t).. heat(t) + backup(t) =e= demand(t);
source_limit(t).. heat(t) * (1 - 1 / cop) =l=
                  fraction * power(t) * (1 - hhv / energy);
power.up(t) = capacity;
heat.up(t) = hp_capacity;

Model dispatch / all /;
Solve dispatch using lp minimizing cost;
abort$(dispatch.solvestat <> 1 or dispatch.modelstat <> 1)
    "Solver did not return an optimal solution", dispatch.solvestat, dispatch.modelstat;

File results / '%result%' /;
results.nd = 10;
results.nw = 0;
put results;
put 'interval,power_mw,heat_mw,backup_mw,cost_eur' /;
loop(t, put t.tl ',' power.l(t) ',' heat.l(t) ',' backup.l(t) ',' cost.l /;);
putclose results;
