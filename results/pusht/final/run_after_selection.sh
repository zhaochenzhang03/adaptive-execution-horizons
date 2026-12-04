#!/bin/bash
# Stage C after lambda selection (lambda = 1.0, alpha = 1). Run from repo root.
set -e
PY=~/miniforge3/envs/pusht_dp/bin/python
F="gym|upgrade|migration|warn|pygame"
L=results/pusht/final/logs
$PY pusht/scripts/run_pusht.py train --out results/pusht/final/models --seeds 1000:1030 --configs "1:1:1;1:1:2" --stream-limit 10 2>&1 | grep -v -iE "$F" > $L/train_sel_s12.log
$PY pusht/scripts/run_pusht.py eval --out results/pusht/final/validation/a1_l1 --seeds 2000:2025 --controllers linucb_s1,linucb_s2 --model-dir results/pusht/final/models/a1_l1 --lam 1 2>&1 | grep -v -iE "$F" > $L/val_sel_s12.log
PROBS=$($PY -c "
import pandas as pd
d=pd.read_csv('results/pusht/final/validation/a1_l1/episodes.csv')
d=d[d.controller.isin(['linucb_s0','linucb_s1','linucb_s2'])]
assert len(d)==75, len(d)
c=d[['n_h1','n_h2','n_h3']].sum(); p=c/c.sum()
print(','.join(f'{x:.4f}' for x in p))")
echo "matched probs (pooled validation h frequency of 3 bandits): $PROBS" | tee $L/matched_probs.txt
$PY pusht/scripts/run_pusht.py eval --out results/pusht/final/test --seeds 4300000:4300050 --controllers linucb_s0,linucb_s1,linucb_s2,matched_c0,matched_c1,matched_c2 --model-dir results/pusht/final/models/a1_l1 --lam 1 --probs $PROBS 2>&1 | grep -v -iE "$F" > $L/test_selected.log
echo ALL_DONE
