"""Milestone check for the Barry Q-learning agent.

Measures the 12/4 milestone: the share of test runs in which Barry passes 10 zappers
(target: at least 90%).

The script trains BigBarry with BarryTraining's own loop (the same episodes, decay
schedule and fixed 1/60 s physics step that `python main.py` uses, but with no window),
then plays test runs with exploration and learning turned off. It can also score the
agent at checkpoints during training, and compare it with fixed strategies (always up,
always down, random). Nothing in the game or the agent is changed: a few methods are
wrapped to watch episodes. Rockets stay off, as they are whenever the agent plays.

Run from src/game, like main.py:
    python evaluate_barry.py                 # one training run + 200 test runs, a few minutes
    python evaluate_barry.py --seeds 0 1 2 3 4 --checkpoints 0 25 50 100 150 --baselines --jobs 6
"""
import argparse
import json
import math
import multiprocessing as mp
import os
import random
import statistics as st
import sys
import time

GAME_DIR = os.path.dirname(os.path.abspath(__file__))
MILESTONE = 10  # zappers passed
TARGET = 90.0   # percent of test runs


def zappers_passed(game):
    """Zappers whose right edge is fully behind Barry (the game only drops passed ones)."""
    px = game.player_pos_x
    behind = sum(1 for ob in game.obstacles_list if ob[0].right < px)
    return (game.obstacle_num - len(game.obstacles_list)) + behind


def run_job(job):
    """Runs one training seed, or the baselines, in a fresh process. Returns its records."""
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"
    os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
    os.chdir(GAME_DIR)  # the game loads its assets by relative path
    if GAME_DIR not in sys.path:
        sys.path.insert(0, GAME_DIR)
    if not job["verbose"]:
        sys.stdout = open(os.devnull, "w")  # BarryTraining prints a line per episode
    random.seed(job["seed"])

    import scripts.game as game_mod
    from scripts.barry_agent import BigBarry
    from scripts.barry_training import BarryTraining

    records = []
    state = {"phase": "train", "ep": 0, "ckpt": None, "capping": False, "up": 0, "down": 0}

    orig_get_action = BigBarry.getAction

    def counting_get_action(self, agent_state, is_evaluating=False):
        action = orig_get_action(self, agent_state, is_evaluating)
        state["up" if action else "down"] += 1
        return action

    BigBarry.getAction = counting_get_action

    orig_update_game = game_mod.Game.update_game

    def capped_update_game(self, main, action=None, is_training=False):
        done = orig_update_game(self, main, action, is_training)
        return True if state["capping"] and self.score >= job["cap"] else done

    game_mod.Game.update_game = capped_update_game

    orig_run_episode = BarryTraining.run_episode

    def run_logged(trainer):
        state["up"] = state["down"] = 0
        score = orig_run_episode(trainer, False)  # no rendering; epsilon and alpha decide the mode
        state["ep"] += 1
        n = state["up"] + state["down"]
        records.append({
            "job": job["name"], "seed": job["seed"], "phase": state["phase"], "ckpt": state["ckpt"],
            "ep": state["ep"], "score": round(score, 1), "zappers": zappers_passed(trainer.game),
            "up_frac": round(state["up"] / n, 3) if n else None,
            "epsilon": round(trainer.agent.epsilon, 4),
            "capped": bool(state["capping"] and score >= job["cap"]),
        })
        return score

    def test_runs(trainer, phase, n, ckpt):
        """Greedy runs that leave training untouched: RNG, epsilon and alpha are restored after."""
        agent = trainer.agent
        saved = (random.getstate(), agent.epsilon, agent.alpha, state["phase"], state["ep"], state["ckpt"])
        agent.epsilon, agent.alpha = 0.0, 0.0
        state.update(phase=phase, ep=0, ckpt=ckpt, capping=True)
        for _ in range(n):
            run_logged(trainer)
        rng, agent.epsilon, agent.alpha, state["phase"], state["ep"], state["ckpt"] = saved
        state["capping"] = False
        random.setstate(rng)

    class EndOfTraining(Exception):
        pass

    def training_episode(self, is_evaluating=False):
        if is_evaluating:
            raise EndOfTraining  # main_loop finished training and entered its endless watch loop
        if state["ep"] == 0 and 0 in job["checkpoints"]:
            test_runs(self, "checkpoint", job["checkpoint_runs"], 0)
        score = run_logged(self)
        if state["ep"] in job["checkpoints"]:
            test_runs(self, "checkpoint", job["checkpoint_runs"], state["ep"])
        return score

    agent = BigBarry()
    trainer = BarryTraining(agent)

    # hyperparameter overrides from the command line (None = keep the code's own value)
    for name, target, attr in (("epsilon", agent, "epsilon"), ("alpha", agent, "alpha"),
                               ("epsilon_decay", trainer, "epsilon_decay"), ("alpha_decay", trainer, "alpha_decay"),
                               ("epsilon_min", trainer, "epsilon_min"), ("alpha_min", trainer, "alpha_min")):
        if job.get(name) is not None:
            setattr(target, attr, job[name])

    if job["name"] == "baselines":
        while trainer.in_menu:  # the same menu skip main_loop does
            trainer.update_dt()
            trainer.menu.update_menu(trainer, is_training=True)
        agent.alpha = 0.0
        state["capping"] = True
        for phase, epsilon, forced in (("random", 1.0, None), ("always up", 0.0, True), ("always down", 0.0, False)):
            if forced is None:
                BigBarry.getAction = counting_get_action
            else:
                def forced_action(self, agent_state, is_evaluating=False, _forced=forced):
                    state["up" if _forced else "down"] += 1
                    return _forced
                BigBarry.getAction = forced_action
            agent.epsilon = epsilon
            state.update(phase=phase, ep=0)
            for _ in range(job["baseline_runs"]):
                run_logged(trainer)
        return records

    if job["episodes"] is not None:
        trainer.training_loops = job["episodes"]
    BarryTraining.run_episode = training_episode
    try:
        trainer.main_loop()  # menu skip + training, unchanged
    except EndOfTraining:
        pass
    BarryTraining.run_episode = orig_run_episode
    records.append({"job": job["name"], "seed": job["seed"], "phase": "weights", "weights": dict(agent.weights)})
    trainer.is_training = True  # main_loop turned it off for watching; True keeps the clock uncapped
    test_runs(trainer, "test", job["test_runs"], trainer.training_loops)
    return records


def wilson(k, n, z=1.96):
    """95% confidence interval for a share, in percent."""
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def share(runs):
    k = sum(1 for r in runs if r["zappers"] >= MILESTONE)
    return (100 * k / len(runs)) if runs else float("nan"), k, len(runs)


def summarize(records, args):
    print(f"\nBarry milestone check: pass {MILESTONE} zappers in at least {TARGET:.0f}% of test runs")
    print(f"(rockets off; test runs stop at {args.cap:.0f} m, about 63 zappers)\n")

    seeds = sorted({r["seed"] for r in records if r["job"] != "baselines"})
    tests = [r for r in records if r["phase"] == "test"]
    if tests:
        print("Test runs after training (exploration and learning off):")
        for s in seeds:
            runs = [r for r in tests if r["seed"] == s]
            pct, k, n = share(runs)
            print(f"  seed {s}: {pct:5.1f}% of {n} runs  (mean {st.mean(r['zappers'] for r in runs):.1f} zappers,"
                  f" {sum(r['capped'] for r in runs)} reached the cap)")
        pct, k, n = share(tests)
        lo, hi = wilson(k, n)
        verdict = "meets" if pct >= TARGET else "misses"
        print(f"  all    : {pct:5.1f}% of {n} runs  (95% CI {lo:.1f}-{hi:.1f})  -> {verdict} the {TARGET:.0f}% target\n")

    ckpts = sorted({r["ckpt"] for r in records if r["phase"] in ("checkpoint", "test")})
    if len(ckpts) > 1:
        print("Share passing 10 zappers by training episodes so far:")
        print("  episodes " + "".join(f"{c:>8d}" for c in ckpts))
        for s in seeds + ["all"]:
            row = []
            for c in ckpts:
                runs = [r for r in records if r["phase"] in ("checkpoint", "test") and r["ckpt"] == c
                        and (s == "all" or r["seed"] == s)]
                row.append(f"{share(runs)[0]:7.1f}%" if runs else "       -")
            print(f"  {('seed ' + str(s)) if s != 'all' else 'all':8s} " + "".join(row))
        print()

    train = [r for r in records if r["phase"] == "train"]
    if train:
        last = max(r["ep"] for r in train)
        size = 25 if last >= 25 else last
        blocks = [(a, min(a + size - 1, last)) for a in range(1, last + 1, size)]
        print("Training episodes (exploration on), mean zappers passed:")
        print("  " + "  ".join(f"{a}-{b}: {st.mean(r['zappers'] for r in train if a <= r['ep'] <= b):.1f}"
                               for a, b in blocks))
        print(f"  epsilon in the last episode: {min(r['epsilon'] for r in train):.2f}\n")

    base = [r for r in records if r["job"] == "baselines"]
    if base:
        print("Fixed strategies:")
        for phase in ("always down", "always up", "random"):
            runs = [r for r in base if r["phase"] == phase]
            pct, k, n = share(runs)
            print(f"  {phase:11s}: {pct:5.1f}% of {n} runs  (mean {st.mean(r['zappers'] for r in runs):.1f} zappers)")
        print()

    for r in records:
        if r["phase"] == "weights":
            print(f"Weights, seed {r['seed']}: " + ", ".join(f"{k} {v:+.1f}" for k, v in r["weights"].items()))


def main():
    p = argparse.ArgumentParser(description="Train the Barry agent without a window and measure the milestone.")
    p.add_argument("--seeds", type=int, nargs="+", default=[0], help="one training run per seed (default: 0)")
    p.add_argument("--episodes", type=int, default=None, help="training episodes (default: the code's own, 200)")
    p.add_argument("--test-runs", type=int, default=200, help="test runs per seed after training (default: 200)")
    p.add_argument("--checkpoints", type=int, nargs="*", default=[],
                   help="also score the agent after these training episodes; 0 = before training")
    p.add_argument("--checkpoint-runs", type=int, default=50, help="test runs per checkpoint (default: 50)")
    p.add_argument("--baselines", action="store_true", help="also play always-up, always-down and random runs")
    p.add_argument("--baseline-runs", type=int, default=300, help="runs per fixed strategy (default: 300)")
    p.add_argument("--baseline-seed", type=int, default=100)
    p.add_argument("--cap", type=float, default=2000.0, help="test runs stop at this distance in metres (default: 2000)")
    p.add_argument("--jobs", type=int, default=1, help="training runs to do in parallel (default: 1)")
    p.add_argument("--out", help="also write every run as JSON lines to this file")
    p.add_argument("--verbose", action="store_true", help="keep BarryTraining's per-episode printout")
    p.add_argument("--epsilon", type=float, default=None, help="starting exploration rate (default: 0.5)")
    p.add_argument("--epsilon-decay", type=float, default=None, help="epsilon multiplier per episode (default: 0.998)")
    p.add_argument("--epsilon-min", type=float, default=None, help="epsilon floor (default: 0.01)")
    p.add_argument("--alpha", type=float, default=None, help="starting learning rate (default: 0.01)")
    p.add_argument("--alpha-decay", type=float, default=None,
                   help="alpha multiplier per episode (default: 0.999); 1.0 keeps alpha constant")
    p.add_argument("--alpha-min", type=float, default=None, help="alpha floor (default: 0.0005)")
    args = p.parse_args()

    common = {"cap": args.cap, "verbose": args.verbose, "epsilon": args.epsilon, "epsilon_decay": args.epsilon_decay,
              "epsilon_min": args.epsilon_min, "alpha": args.alpha, "alpha_decay": args.alpha_decay,
              "alpha_min": args.alpha_min}
    jobs = [dict(common, name=f"seed {s}", seed=s, episodes=args.episodes, test_runs=args.test_runs,
                 checkpoints=set(args.checkpoints), checkpoint_runs=args.checkpoint_runs) for s in args.seeds]
    if args.baselines:
        jobs.append(dict(common, name="baselines", seed=args.baseline_seed, baseline_runs=args.baseline_runs))

    start = time.time()
    records = []
    ctx = mp.get_context("spawn")
    with ctx.Pool(processes=max(1, min(args.jobs, len(jobs))), maxtasksperchild=1) as pool:
        for job_records in pool.imap_unordered(run_job, jobs):
            records += job_records
            name = job_records[0]["job"] if job_records else "?"
            print(f"finished {name} after {time.time() - start:.0f} s", flush=True)

    if args.out:
        with open(args.out, "w") as f:
            for r in records:
                f.write(json.dumps(r) + "\n")
    summarize(records, args)


if __name__ == "__main__":
    main()
