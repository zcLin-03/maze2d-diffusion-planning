# Diffusion motion planning in Maze2D

**A path can pass every geometric check and still lose clearance during execution.** In Maze2D, the controller overshot a turn on seed 314. The selected plan stayed outside the wall buffer. The executed trajectory entered it for eight consecutive segments.

![Maze2D route and zoomed view of the turn where the executed trajectory crosses the clearance limit](clearance.png)

I compared a single diffusion sample with a filter that screens eight samples from the same frozen model. For each wall, the filter expands the bounding box by the particle radius (0.10) plus a margin (0.01). It checks every line segment, including boundary touches. An incursion into this conservative buffer is a clearance violation. It does not establish physical wall penetration.

| Test metric · 50 requests | Single sample | Eight samples + filter |
|---|---:|---:|
| Reached the goal at least once | 50/50 | 48/50 |
| Requests rejected | 0/50 | 2/50 |
| Plans entering the buffer | 3/50 | 0/48 |
| Executions entering the buffer | 6/50 | 2/48 |
| Median recorded time per request | 0.62 s | 5.40 s |

Two requests had no eligible candidate. Both count as failures for goal reach, and neither produced a trajectory to check. The timing compares one sampling call with the full sequential pipeline, including eight draws, checks, ranking and file writes. **The next experiment** would rank candidates by clearance during a simulated controller rollout and measure the extra latency.

<details>
<summary>Experimental protocol and data</summary>

- Environment: D4RL `maze2d-umaze-v1`, 128 planned states and a 300-step rollout. Both methods used the same controller and frozen 10,000-step EMA checkpoint.
- Reject nonfinite states or actions, endpoint errors above 1e-5 and paths touching expanded walls. Rank survivors by normalized length plus the mean squared turning angle in units of π. Break ties by candidate index.
- The table uses seeds 300–349 (`new50`). The earlier 60 diagnostic runs (`old60`) are kept separate in [planning.csv](planning.csv).
- [trace.json](trace.json) contains wall geometry, candidate 6 and the recorded rollout for seed 314. The segment check in [analyze.py](analyze.py) uses only these coordinates.

</details>

This AI-assisted reproduction builds on [Diffuser](https://github.com/jannerm/diffuser) and [D4RL](https://github.com/Farama-Foundation/D4RL). The eight-candidate filter is an experimental extension.

## Reproduce the analysis

Checks the two cohorts separately and recomputes the intersections for the selected trace. This package contains evaluation data and code. Training and simulator rollouts require the original environment.

Python 3.9+ with the standard library is sufficient.

```bash
python analyze.py
python -m unittest -v
```

[All engineering projects](https://github.com/2339608419/robotics-portfolio)
