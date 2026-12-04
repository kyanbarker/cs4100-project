# Barry's Big Blast: Milestone Progress Report

December 4, 2026 · Ran Guo

Team: Jesse Garcia, Kyan Barker, Ran Guo. Halfway milestone, CS 4100 Fall 2026.

We met the 12/4 milestone in testing. After 200 training episodes, our Q-learning agent passes 10 zappers in 96.6% of test runs, against a target of 90%, with rockets turned off. The working code is on a branch that is not yet merged.

## Report: what we have done

We play a pygame clone of Jetpack Joyride, forked from Gustavo Pauli's [Jetpack-Goodride](https://github.com/Gustavo-Pauli/Jetpack-Goodride), with approximate Q-learning. This first subproblem has zappers only: random heights, the game's speed ramp on, rockets off.

**Formulation.**

- **State:** Barry's height and vertical and horizontal speed, plus the zappers' hitboxes, read from the game at each decision.
- **Actions:** thrust on or off, held for 10 frames (1/6 s). Physics runs on a fixed 1/60 s step, in training and in play.
- **Reward:** +1 per frame alive and −700 on hitting a zapper, which ends the episode. Discount γ = 0.99 per decision.

**Algorithm.** Q(s, a) = w · f(s, a), a linear function of six features. Each feature comes from simulating the game's own vertical physics 10 frames ahead under action a:

- `hits_zap`: Barry touches a zapper on the way.
- `trapped`: no escape within the next second by holding either action.
- `danger_after`: how close the next zapper is, if Barry ends up level with it.
- `on_floor_after`, `on_ceiling_after`, and a constant `bias`.

Training is ε-greedy for 200 episodes, with ε starting at 0.5 and α at 0.01, both decayed each episode. It takes about 20 seconds with drawing turned off.

**Results.** We scored the agent with exploration and learning off, over 5 independent training runs:

![Line chart: share of test runs that pass 10 zappers by training episode, for each of 5 training runs and pooled, against the 90% milestone and the best fixed strategy (always press down, 16.3%). Every training run clears the 90% milestone by episode 100, ending at 96.6%.](milestone-learning-curve.png)

*Headless test of commit 7a02c2f, Dec 4 2026 · 5 training runs, each scored on 50 test runs per checkpoint and 200 at episode 200 · fixed strategies 300 runs each*

Every run is at or above 90% from episode 100 on. 957 of the 1,000 final test runs reached the test's 2,000 m cap (about 63 zappers).

All five runs end with nearly the same weights. Always pressing up passes 10 zappers in 15% of runs, and random play in 1%.

**Supporting work.** We ported the PA1 and PA3 search, MDP and Q-learning code into a game-independent library, with 17 unit tests on toy problems that all pass. We also documented the game's physics and state, and wrote a script that reruns the milestone test (`src/game/evaluate_barry.py`).

## Reflect: the milestone

We met the milestone for the zapper-only problem, after rebuilding a first agent that could not learn. Formulation, research, planning and implementation are done for this subproblem; the more complex subproblem planned for Nov 22–28 (moving obstacles such as rockets) is not.

**What was harder than expected.**

1. **The game was not built for an agent.** Its logic is mixed with drawing, its time step follows the real clock, and a crash is reported a frame late. We added a fixed 1/60 s step, a same-frame collision flag and a no-drawing mode for training.
2. **Our first agent could not learn.** Its features ignored the action, so both actions always had the same Q-value and it played at random. Its saved state also shared obstacle objects with the live game, and episodes never ended after a crash. Look-ahead features that depend on the action, a copied state and a reset after each crash fixed this.
3. **Deciding every frame did not work.** One frame of thrust barely moves Barry, so the two actions' Q-values stayed almost equal. Holding each action for 10 frames fixed it.
4. **The death penalty was too small.** At −100, the agent learned to hold thrust, reach about 300 m and die every time. At −700 it learned to dodge.
5. **Training scores hid the progress.** Exploration is still 34% at episode 200, so the scores printed during training stay low. Separate test runs with exploration off showed the real performance.

**Not done yet.** There is no search (A\*) or value-iteration agent for the game; the library versions exist and pass their tests. We also trained in the real game with drawing off, instead of the separate headless simulator we had planned after reviewing the proposal.

**Extra work.** The game-independent library, its tests and the milestone test script were not part of the proposed milestone.

## Replan: the next two weeks

Our immediate next step is to merge the working agent into `master`, then turn rockets on and retest.

1. **Dec 5–11 (draft report due Dec 11).** Merge the working agent into `master` and fix normal play, which currently crashes. Turn rockets on, retrain, and rerun the milestone test. Start the draft report from this document.
2. **Dec 12–18 (final report due Dec 18).** Try A\* with replanning, or value iteration on a discretized state, on the zapper-only problem, and compare it with Q-learning. Finish the analysis and the final report.

**New milestones.** Pass 10 obstacles in at least 90% of runs with rockets on, by Dec 11. Stretch goal: a search or value-iteration agent on the zapper-only problem, by Dec 18.
