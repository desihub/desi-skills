# Slurm patterns at NERSC (current system: Perlmutter)

Generic Slurm advice that `SKILL.md` only summarizes. QOS rules live in
`qos.md`, GPU specifics in `gpu.md`.

Reference documentation: <https://docs.nersc.gov/jobs/>.

## Cores, tasks and `-c`

`-c` counts **logical** CPUs (hyperthreads). A CPU node has 128 physical / 256
logical CPUs; a GPU node's host CPU has 64 physical / 128 logical. NERSC's rule
is `-c = 2*floor(128/tasks_per_node)` on CPU nodes and
`2*floor(64/tasks_per_node)` on GPU nodes.

**Always pass `-c` to `srun` too**: `srun -n 1` without `-c` gives the step a
single CPU, even on a whole node. Use `--cpu-bind=cores` when NUMA locality
matters.

Check: <https://docs.nersc.gov/jobs/affinity/>.

## When to use `srun`

- Always use `srun` for MPI-parallel work (mpi4py, C/C++ with MPI). Without it,
  a command inside `sbatch` runs on the first node only.
- Scripts that do not use MPI need no `srun`. They then run on one node only,
  even if `#SBATCH -N` asks for more.
- `srun` on a login node with no allocation submits a tiny default job; this is
  almost always a mistake. `salloc` first.

## Choosing a parallelism strategy

- Many DESI tasks are embarrassingly data-parallel: use MPI/mpi4py, Python
  `multiprocessing`, dask, or GNU parallel.
- Measure throughput against parallelism settings (MPI ranks,
  `OMP_NUM_THREADS`, number of processes) on a small input before a large run.
  Using every core is not always fastest (memory bandwidth, I/O).
- Serial (single-threaded) code belongs in the `shared` QOS, or should be
  spread over many inputs with GNU parallel. `regular` charges the whole node
  (256 logical CPUs) even if you use one core.
- The scheduler favors wide, short jobs: a 20-node 1-hour job is preferred
  over one 1-node 20-hour job or twenty 1-node 1-hour jobs.

## Job arrays and pending jobs

- `--array=1-1000%50` runs 1000 tasks with at most 50 at a time.
- `scontrol show job <ID>` on a pending job gives the reason (Resources,
  Priority, ...). `sqs` is NERSC's friendlier `squeue`.

## Surviving SSH disconnects

`salloc` shells die when SSH closes, and the allocation (with every `srun`
step in it) ends with them, so backgrounding a step with `nohup`/`setsid`
inside `salloc` does not help. Options that survive:

```bash
# 1. Run salloc inside tmux (or screen) on the login node, then reattach.
#    Note the login node name (e.g. login05): you must ssh back to that node.
tmux new -s work
salloc -N 1 -C cpu -q interactive -t 2:00:00 -A <account>
srun -n 1 -c 256 python -u long_job.py > job.log 2>&1
# detach: Ctrl-b d; later: ssh <loginNN>, then tmux attach -t work

# 2. Use sbatch: fully detached, and the right choice for anything long.
```

For long interactive sessions (Jupyter, an editor) use
[JupyterHub](https://jupyter.nersc.gov): it starts its own Slurm job and
persists across browser disconnects.

## Restartable jobs

`preempt` and `overrun` jobs can be stopped and requeued mid-run. Use
`--requeue --open-mode=append`, checkpoint often, and make each step
idempotent.

---
_Last verified: 2026-12-03 (moved from SKILL.md; `-c` rule and `srun -c`
behavior checked with salloc on Perlmutter, job 62591409)._
