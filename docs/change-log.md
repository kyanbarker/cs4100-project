# cs4100-project — Change Log

December 4, 2026 · Ran Guo

## Overview

The team's 14 commits (Nov 6 to Nov 29, 2026) turned a forked Jetpack Joyride clone into a testbed for course AI agents, ending with a Q-learning agent its author calls "almost done".

The project is *Barry's Big Blast*, the CS 4100 Fall 2026 final project of Jesse Garcia, Kyan Barker and Ran Guo. The game is a fork of Gustavo Pauli's [Jetpack-Goodride](https://github.com/Gustavo-Pauli/Jetpack-Goodride), whose 28 commits (Aug 2021 to Mar 2023) make up the rest of the 42 on `master`.

The team's work falls into four parts:

1. **Restructure.** Moved the fork under `src/game/` and added the proposal and course handout (Kyan, Nov 6).
2. **Agent library.** Added the PA1–PA3 course code, a reusable `src/agents/` library with unit tests, and design docs (Ran and Kyan, Nov 18).
3. **Cleanup.** One root `.gitignore`, no committed `__pycache__`, stale TODO files removed (Jesse and Kyan, Nov 18–19).
4. **Barry agent.** A "Peter" player skin, then a Q-learning agent that flies Barry (Jesse, Nov 18–29).

One more commit, "the working stuff", is on `origin/jessebranch` and not merged into `master`. In a headless test, its agent meets the 12/4 milestone (see Training results).

## Commit timeline

Fourteen commits reached `master` from Nov 6 to Nov 29, 2026, changing 95 files (+3,875 / −81 lines). Two more, from Dec 4, are not on `master` yet: `7a02c2f` on `origin/jessebranch`, and `9121d0d` on `origin/milestone-check`, which builds on it.

| Date (2026) | Commit | Author | Change | Size (lines) |
| --- | --- | --- | --- | --- |
| Dec 4 | `9121d0d` | Ran | **Not on `master`** (on `origin/milestone-check`, on top of `7a02c2f`). Adds `src/game/evaluate_barry.py`, a headless milestone check, plus a line in the README | +265 |
| Dec 4 | `7a02c2f` | Jesse | **Not on `master`** (on `origin/jessebranch`). "the working stuff": reworks `barry_agent.py`, `barry_training.py` and `game.py`; adds 5 lines to `settings.py` | +207 / −105 |
| Nov 29 | `4655077` | Jesse | "almost done with q learning barry agent.": expands the agent and training script; edits `main.py`, `game.py`, `menu.py`, `tools.py` | +202 / −46 |
| Nov 23 | `2e6a782` | Jesse | Merges `origin/master` into the agent work | merge |
| Nov 23 | `a6d8330` | Jesse | "started to add barry agent class": new `barry_agent.py`, stub `barry_training.py`, hooks in `main.py` and `game.py` | +118 / −5 |
| Nov 19 | `57b4aae` | Kyan | Folds `src/game/.gitignore` into the root one; deletes `src/game/todo.md` and the empty `TODO.md` | +12 / −186 |
| Nov 18 | `26c5e27` | Kyan | Merges branch `add-agents-and-docs`; the merge leaves out `prompt.md` | merge |
| Nov 18 | `81d82b5` | Kyan | Deletes six committed `.pyc` files and ignores `__pycache__/` | +1 |
| Nov 18 | `6be15dd` | Jesse | "peter": adds Peter skin sprites and makes Peter the starting skin | +2 / −2 |
| Nov 18 | `9b1ec72` | Jesse | Ignores `.DS_Store` | +1 |
| Nov 18 | `45cee85` | Jesse | Adds the standard Python `.gitignore` template at the root | +223 |
| Nov 18 | `a9b6c8b` | Kyan | Adds `src/agents/` (search, MDP, RL), unit tests, `feedback.md`, three design docs and `prompt.md` | +1,780 / −9 |
| Nov 18 | `95cd029` | Ran | "added PA1-3": copies the PA1–PA3 solutions into `src/agents/PA1`–`PA3` | +1,611 |
| Nov 6 | `2467ef4` | Kyan | "organizing": moves `game/` to `src/game/`, writes the README, renames the proposal | +25 |
| Nov 6 | `7c584a9` | Kyan | Adds the proposal and the course handout `docs/project.pdf` | +97 |
| Nov 6 | `b42639e` | Kyan | "create game dir": moves the upstream game into `game/` | 0 (72 renames) |

Sizes count text lines only; sprites, the PDF and `.pyc` files are left out. Before Nov 6, 2026 the history is the upstream game: 28 commits by Gustavo Pauli from Aug 21, 2021 to Mar 10, 2023 that built the menu, shop, skins, rockets, particles, audio and death screen.

## Changes by area

The team's changes fall into eight areas. Only two of them, the Barry agent and the Peter skin, change the forked game's code.

| Area | What changed | Where | Commits |
| --- | --- | --- | --- |
| Repo layout | Upstream game moved from the repo root to `src/game/`; root README maps the repo | `src/game/`, `README.md` | `b42639e`, `2467ef4` |
| Project docs | Proposal and course handout; a review of the proposal; docs on the game's physics, on the agent library, and a plan to connect the two | `docs/`, `feedback.md` | `7c584a9`, `2467ef4`, `a9b6c8b`, `57b4aae` |
| Course code | PA1 (search), PA2 (minimax, expectimax) and PA3 (value iteration, Q-learning) solutions, copied as they were | `src/agents/PA1`–`PA3/` | `95cd029` |
| Agent library | Pacman-free ports using only the standard library: `search.py` (BFS, DFS, UCS, A\*, weighted A\*), `mdp.py` (value iteration), `rl.py` (Q-learning, approximate Q-learning, `train`, `evaluate`) | `src/agents/*.py` | `a9b6c8b` |
| Tests | 17 unit tests on toy problems (grid maze, tiny gridworld, toy jetpack); all pass on Python 3.9.6 as of Dec 4 | `test/` | `a9b6c8b` |
| Barry agent | New `barry_agent.py` and `barry_training.py`; `game.py` lets the agent steer, seeds zapper heights and turns rockets off while training; `menu.py` skips the menu; `main.py` starts training by default; `tools.py` adds `flipCoin` | `src/game/main.py`, `src/game/scripts/` | `a6d8330`, `4655077` |
| Peter skin | Two new sprites; Peter replaces Blue as the starting skin | `src/game/assets/sprites/skins/`, `src/game/main.py` | `6be15dd` |
| Repo hygiene | One root `.gitignore` (Python template plus `.DS_Store`, `.idea/`, `__pycache__/`, `src/reference/`); committed `.pyc` files deleted; `TODO.md`, `src/game/todo.md` and `prompt.md` removed | `.gitignore` | `45cee85`, `9b1ec72`, `81d82b5`, `26c5e27`, `57b4aae` |

The final report has to say what the team changed in the forked game (`feedback.md`); the Barry agent and Peter skin rows are that list.

## Barry Q-learning agent

`BigBarry` is an approximate Q-learning agent that plays inside the real pygame game. On `master` its two actions always score the same, so it plays at random; the unmerged Dec 4 commit on `jessebranch` fixes that and most other blockers.

Running `python main.py` now starts `BarryTraining` and skips the menu, because `training = True` is hard-coded. Each step, the game is snapshotted into an `AgentInfo`, and `BigBarry.getAction` picks thrust or no thrust ε-greedily from Q = w · f. The game then applies the action, and `BigBarry.update` moves the weights toward reward + γ · max Q. Rockets are off whenever the agent plays.

| Aspect | `master` (`4655077`, Nov 29) | `jessebranch` (`7a02c2f`, Dec 4, unmerged) |
| --- | --- | --- |
| Features | 9 state features: height, both velocities, distance to the next two zappers, distance to ceiling and floor | 6 features from simulating where Barry ends up if he holds the action: `bias`, `hits_zap`, `trapped`, `danger_after`, `on_floor_after`, `on_ceiling_after` |
| Action choice | No feature depends on the action, so Q(up) = Q(down) and every pick is a coin flip | Each action gets its own Q-value |
| Decisions | Every frame | Every 10 frames (`FRAME_SKIP`), holding the action in between |
| Reward | Running frame count (1, 2, 3, …); −100 once dead | +1 per frame alive; −700 on the crash |
| Episodes | Never end: `playing` turns false only when someone clicks Shop on the death screen, so training stays in episode one, updating with −100 every frame | A fresh `Game` each episode; it ends on the frame Barry hits a zapper, with no future value added |
| Training run | `training_loops = 1000`, but the first episode never exits | 200 episodes, then greedy play at 60 FPS until the window closes |
| Game coupling | `Game.update_game` takes the agent, picks the action and runs the Q-update itself | `Game.update_game` takes only the action and returns whether Barry crashed; the training loop does the rest |
| Time step | Twice the real frame time (`tick() / 500`) | Fixed 1/60 s in training and evaluation |
| Rendering | Every frame, plus debug prints every frame | Off while training (about 80× faster, per a code comment); on for evaluation |
| Zapper heights | Seeded (`random.Random(12)`) while training | Random again; the seeding is commented out |
| Saved state | Shares the game's obstacle rects, which the game moves in place, so the "before" state changes with the game | Copies the rects |
| Rates | α 0.002, ε 0.05, γ 0.9 | γ 0.99; ε 0.5 and α 0.01, decayed each episode to about 0.34 and 0.008 by episode 200 (floors 0.01 and 0.0005) |

Neither version uses `src/agents/rl.py` or the headless simulator proposed in `docs/adaptation-plan.md`; both train inside the real game. `jessebranch` does adopt the plan's fixed 1/60 s step, frame skip, +1 / −D reward and decaying ε.

## Training results on `jessebranch`

In a headless test, the `jessebranch` agent passed 10 zappers in 96.6% of 1,000 test runs after its 200 training episodes, above the 90% milestone.

![Line chart: share of test runs that pass 10 zappers by training episode, for each of 5 training runs and pooled, against the 90% milestone and the best fixed strategy (always press down, 16.3%). Every training run clears the 90% milestone by episode 100, ending at 96.6%.](milestone-learning-curve.png)

*Headless test of commit 7a02c2f, Dec 4 2026 · 5 training runs, each scored on 50 test runs per checkpoint and 200 at episode 200 · baselines 300 runs each*

Slow-learning runs caught up by episode 100, and every run stayed at or above 90% from then on.

957 of the 1,000 final test runs reached the test's 2,000 m cap (about 63 zappers), so the agent usually survives far past the milestone. All five runs ended with nearly the same weights; `hits_zap`, for example, landed between −550 and −600.

Always pressing up passes 10 zappers in 15% of runs, and random play in 1%. The scores printed during training understate the agent. They rise only from 2.5 to 5.8 zappers per episode, because ε is still 0.34 at episode 200.

Method: the branch's own training loop and fixed 1/60 s step, run without a window, repeated as 5 independent training runs. Test runs turn exploration and learning off; zapper heights are random and the speed ramp is on. Rockets are off, as they are in the code.

## Current state and open items

As of Dec 4, the `jessebranch` agent meets the 12/4 milestone in testing, but that code is not on `master`. Human play crashes on both branches.

- [ ] **Merge `jessebranch`.** Its agent passes the milestone in testing; `master` still has the agent that plays at random and never ends an episode.
- [ ] **Fix human play.** With `training = False`, `Main.main_loop` calls `update_menu(self)` without the new `is_training` argument, which raises `TypeError` on both branches. On `master`, `update_game(self)` also lacks its new `barry_agent` argument.
- [x] **Add the milestone check to the repo.**

    `src/game/evaluate_barry.py` is on branch `milestone-check`, pushed Dec 4. The branch also carries the `jessebranch` commit, so merging it brings in both. Run it from `src/game` with `python evaluate_barry.py`.

- [ ] **Test with rockets on.** The milestone result had rockets off; the real game fires them after the first six zappers.
- [ ] **Pick an architecture.** Keep training inside pygame, or build the headless simulator from `docs/adaptation-plan.md` (`src/jetpack/`, not started).
- [ ] **Connect or drop the library.** `BigBarry` re-implements approximate Q-learning instead of using `src/agents/rl.py`, so the 17 passing tests do not cover the game agent.
- [ ] **Start the other two agents.** Search (A\*) and value iteration have library code and toy tests, but nothing for the game.
- [ ] **Confirm repo visibility.** `docs/agents.md` notes the PA solutions are Berkeley-licensed and should not be published.
- [ ] **Check `prompt.md`.** Merge `26c5e27` left it out; restore it from `a9b6c8b` if that was not intended.
- [ ] **Write `contributing.md`.** Still a todo in the README.
