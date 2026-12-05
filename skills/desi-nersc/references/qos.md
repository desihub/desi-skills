# NERSC QOSes (Perlmutter)

Pick a queue with `-q NAME` and the node type with `-C cpu` or `-C gpu`. **CPU and GPU
jobs use the same QOS names** (`debug`, `regular`, `shared`, `interactive`, ...). Only
`-C` changes.

```bash
sbatch -C gpu -q regular -N 1 --gpus-per-node=4 ...   # correct
sbatch -C gpu -q gpu_regular ...                      # rejected: "does not match any supported policy"
```

`sacctmgr show assoc` and `scripts/where_am_i.sh` list *internal* names such as
`gpu_regular`, `gpu_shared`, `regular_0` and `regular_1`. Slurm maps the names you
submit with onto these internal names. **Do not pass the internal names to `-q`.**

Authoritative limits and charge factors: <https://docs.nersc.gov/jobs/policy/>.

| QOS | Use | Submit with | Differences between `-C cpu` and `-C gpu` |
|---|---|---|---|
| `debug` | Quick tests, ≤30 min, ≤8 nodes | `sbatch` or `salloc` | None. It is the default QOS if you omit `-q`. |
| `interactive` | Interactive shell, ≤4 h, ≤4 nodes | **`salloc` only** | None |
| `shared_interactive` | Interactive on part of a node, ≤4 h | **`salloc` only** | GPU: 1–2 GPUs |
| `regular` | Production; whole nodes, ≤48 h | `sbatch` | Big-job discount (charge factor 0.75): GPU jobs on ≥128 nodes, CPU jobs on ≥256 nodes |
| `shared` | Part of a node, ≤ half a node, ≤48 h; charged for the fraction used | `sbatch` | **CPU:** set `-c` and `--mem`. **GPU:** 1 or 2 GPUs (3 is rejected), each with a fixed share of CPUs and memory |
| `preempt` | Cheaper and can be preempted. **Request at least 2 h** (shorter requests are rejected) | `sbatch` | None |
| `debug_preempt` | Discounted debug that can be preempted after 5 min | `sbatch` | Charge factor 0.5 (CPU) / 0.25 (GPU) |
| `premium` | Higher priority at 2–4× cost. Not enabled for every account (rejected for `desi` as of the last check) | `sbatch` | None |
| `overrun`, `shared_overrun` | Free, lowest priority. **Only when the project's allocation is exhausted** | `sbatch` | None |

## Picking a QOS

- Want an interactive shell for editing or debugging: `salloc -q interactive` (whole
  node) or `salloc -q shared_interactive` (part of a node; the cheaper choice for 1–2 GPUs
  or a few cores).
- Want to check that a script even starts: `-q debug`.
- Real work that uses whole nodes: `-q regular`.
- Serial or lightly threaded work: `-q shared`. `regular` charges for the full node even
  if you use one core.
- Long checkpointable runs: `-q preempt` with `-t ≥ 2:00:00`, `--requeue`,
  `--open-mode=append`, and frequent checkpoints.

## Check live values

```bash
# The QOS your account may use (internal names; see the warning above)
sacctmgr -nP show assoc where user=$USER format=Account,QOS
# Limits per QOS
sacctmgr show qos format=Name%25,MaxWall,MaxTRESPU%30,MaxJobsPU,MaxSubmitPU
# Ask Slurm whether a request is accepted, without submitting it
sbatch --test-only -A <account> -C gpu -q shared -n 1 -G 1 -t 5 --wrap=hostname
```

`--test-only` exists only for `sbatch`. `salloc` has no such option. If a request fails
with "does not match any supported policy", the QOS/constraint/size combination is
invalid. If it fails with a balance message, the policy was accepted.

---
_Last verified: 2026-12-03, using `sbatch --test-only -A desi` for every QOS with both
`-C cpu` and `-C gpu` (`gpu_regular` rejected; GPU `shared` accepts 1–2 GPUs and
rejects 3; `preempt` rejects `-t` under 2 h), and against docs.nersc.gov/jobs/policy._
