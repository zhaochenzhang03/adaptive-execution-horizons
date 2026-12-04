# Push-T video update: speaking script, slide and figures

This is an add-on slide for the completed BipedalWalker poster and video. Every number comes from the completed Push-T final experiment: `final/analysis/comparison_table.md` and `final/analysis/paired_stats.csv`, on 50 held-out official test seeds. None of the results are preliminary.

## Slide title

**Adding a manipulation benchmark: adaptive execution horizons on Push-T**

## Slide bullets

- **Setup:** frozen official Diffusion Policy checkpoint (Push-T, low-dim). One policy call predicts 8 executable actions; a LinUCB bandit picks h ∈ {1, 2, 3}. λ was selected on validation seeds only.
- **Compute:** LinUCB used 0.37 calls/step, 26 % fewer than fixed h = 2 (0.50). Score was 0.859 vs 0.876.
- **Statistics:** no difference was significant against fixed h = 1/2/3, uniform random or matched-mix random (all Holm p = 1.0). LinUCB did not beat random selection.
- **Takeaway:** the official open-loop horizon (8 actions per call) scored highest (0.911) at the lowest compute (0.13 calls/step). With this policy, frequent replanning does not help.

## Recommended layout (16:9)

| Position | Content |
|---|---|
| Top | Title |
| Left column (about 55 %) | Fig. 1 (`figures/fig1_score_vs_compute.png`), large |
| Right column, top | Fig. 2 (`figures/fig2_paired_differences.png`) |
| Right column, bottom | Bullets |
| Optional second slide or inset | Demo video `videos/pusht_seed4300000_fixed2_uniform_linucb.mp4`; Fig. 3 (`figures/fig3_horizon_distribution.png`) |

## Figure captions

- **Fig. 1:** Push-T task score vs. diffusion-policy calls per step, 50 held-out test seeds. The dashed line is the 0.50 calls/step budget. LinUCB (star) sits among the fixed and random controllers. The official 8-step execution (triangle) is best and cheapest.
- **Fig. 2:** Paired score differences, LinUCB minus each baseline, with 95 % bootstrap CIs over 50 seeds. Every interval crosses zero, and no comparison is significant after Holm correction.
- **Fig. 3:**
  - *Left:* the bandits never chose h = 1 at test and mostly chose h = 3.
  - *Right:* the mean chosen h drops when the block is far from the goal or the predicted chunk is spread out. This is correlational.
- **Video:** first three test seeds, chosen by a fixed rule (not cherry-picked). From left to right: fixed h = 2, uniform random, LinUCB. Each tile shows the executed action, the current h, the calls so far and the running score.

## Speaking script (about 80 seconds, about 210 words)

> After finishing the poster, I wanted to know whether the BipedalWalker result would hold for a stronger policy on a task that diffusion policies are actually designed for. So I added Push-T, a contact-rich manipulation benchmark from the original Diffusion Policy paper, and used the official pretrained checkpoint, completely frozen.
>
> I kept the method the same. Each policy call predicts eight executable actions, and a LinUCB bandit decides whether to run one, two or three of them before replanning, using features of the state and of the predicted chunk. Lambda was chosen on validation seeds only, and everything was tested once on the fifty official test seeds.
>
> The result is negative. LinUCB scored 0.859 at 0.37 calls per step. Fixed h equal to two scored 0.876 at 0.50, uniform random 0.867, and matched-mix random 0.865. None of these differences is significant after Holm correction, so LinUCB does not beat random selection. The clearest finding is that the official setting, executing all eight actions, scored highest, 0.911, with only 0.13 calls per step.
>
> So Push-T strengthens the cautious reading of my poster: varying the horizon can save compute, but I have no evidence that the bandit learns when to replan better than chance. A natural next step is to let the bandit choose among longer horizons, like four to sixteen, where the real compute savings are.

## Notes for recording

- Use "0.859" and similar three-digit values exactly as above. All come from `final/analysis/comparison_table.md`.
- Do not say LinUCB "matches" or "is equivalent to" the baselines. The CIs are fairly wide (for example −0.055 to +0.014 against fixed h = 2), so the data show **no detected difference**, not equivalence.
- The demo shows the first three test seeds. They illustrate the controllers' behaviour, not typical scores; the table holds the scores.
