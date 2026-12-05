---
name: desi-nersc
description: Use when working at NERSC (Perlmutter) - whenever $NERSC_HOST is set, the user runs Slurm commands (salloc, sbatch, srun), or touches /global/cfs, /dvs_ro, /pscratch, /global/common/software, or module load. Covers choosing the Slurm account and QOS, CPU and GPU job scripts, core counts, login-node limits, filesystems and quotas ($HOME, $PSCRATCH purge, CFS), DESI software environments, and finding DESI spectroscopic productions.
license: MIT
compatibility: Requires a shell on a NERSC system (Perlmutter) with Slurm; DESI paths need desi group membership.
---

# Working at NERSC

NERSC is the DOE supercomputing center at LBL. The current system is
**Perlmutter** (CPU nodes: 2x AMD Milan; GPU nodes: 1x Milan + 4x A100). The
examples are written for it; account, QOS, CFS and JupyterHub conventions carry
across systems.

Hard rules:

- **Never run real work on a login node.**
- **Ask the user which account to pass with `-A`**, and tell them the DESI
  collaboration default is `-A desi` (for CPU and GPU jobs alike).
- **Write big outputs to `$PSCRATCH`**, read DESI data from `/dvs_ro`.
- **Test parallelism on a small input before large runs.**
- **Don't hardcode NERSC paths or features into core code.**
- Follow NERSC's agent guidance: <https://docs.nersc.gov/development/coding-agents/>
  (and the `AGENTS.md`/`CLAUDE.md` at <https://github.com/nersc/coding-agents>).
  Agents must stay supervised; the user is responsible for what they run.

## Where am I? (do this first)

Paths in this skill are relative to the skill's directory.

```bash
scripts/where_am_i.sh     # login vs compute, allocation, accounts and QOS
```

A `login*` hostname with no `$SLURM_JOB_ID` means a login node: fine for
editing, git, `module avail`, light Python and small file operations. Each
user there is capped (as of 2026-05-28: **30 GB memory and 12.5% of the
node's CPUs**). Check the caps with
`cat /sys/fs/cgroup/user.slice/user-$(id -u).slice/memory.max` or at
<https://docs.nersc.gov/systems/perlmutter/timeline/>.

## Launching jobs

| Situation | Use |
|---|---|
| Interactive work, debugging | `salloc -q interactive` (whole node) or `-q shared_interactive` (part of a node) |
| Short tests (≤30 min) | `-q debug` |
| Batch | `sbatch -q regular` |
| Serial or less than a node | `-q shared` (CPU; or 1–2 GPUs) |
| Many variants | `sbatch --array=1-N` |
| Cheap, restartable | `-q preempt` (request ≥2 h) |
| Long interactive sessions | [JupyterHub](https://jupyter.nersc.gov) |

QOS names are the same for CPU and GPU (`-C cpu` / `-C gpu`). Names such as
`gpu_regular` that `sacctmgr` shows are internal and rejected by `-q`. Full
table and limits: `references/qos.md`. Check any request without queueing it:
`sbatch --test-only job.sbatch`.

```bash
salloc -N 1 -C cpu -q interactive -t 60 -A <account>
salloc -N 1 -C gpu -q interactive -t 60 -A <account> --gpus-per-node=4
salloc -C cpu -q shared_interactive -c 16 --mem=32G -t 2:00:00 -A <account>
salloc -C gpu -q shared_interactive -G 1 -c 32 -t 1:00:00 -A <account>
```

Batch template: `assets/job.sbatch`. Its core lines:

```bash
#SBATCH -A <account>          # ask the user; DESI default: desi
#SBATCH -C cpu                # or gpu
#SBATCH -q regular
#SBATCH -N 1 --ntasks-per-node=1
#SBATCH -c 256                # 2*floor(128/tasks) on cpu, 2*floor(64/tasks) on gpu
#SBATCH -t 04:00:00           # always set
#SBATCH -o slurm-%x-%j.out    # any log directory must already exist

srun -n $SLURM_NTASKS -c $SLURM_CPUS_PER_TASK --cpu-bind=cores python myscript.py
```

Key facts (details in `references/slurm.md`):

- `-c` counts logical CPUs: 256 per CPU node, 128 per GPU node. Pass `-c` to
  `srun` too, or the step gets one CPU.
- Use `srun` for MPI work; it is the only way to use more than one node.
  Non-MPI scripts run on one node without `srun`.
- `regular` charges a whole node even for one core: use `shared` for serial code.
- GPU jobs: `references/gpu.md` (`MPICH_GPU_SUPPORT_ENABLED=1`, binding, `hbm80g`).

## Filesystems

| Path | Use | Notes |
|---|---|---|
| `$HOME` | code, dotfiles | 40 GB / **1M inodes**; backed up |
| `$PSCRATCH` (`$SCRATCH`) | big I/O, intermediate outputs | ~20 TB; **purged after ~8 weeks** of inactivity |
| `/global/cfs/cdirs/<project>` | durable shared data | per-project quota; DESI users write only under `users/$USER` |
| `/dvs_ro/cfs/cdirs/<project>` | cached read-only CFS | use for reading inputs |
| `/global/common/software/<project>` | shared environments | fast imports; read-only on compute |

Default outputs to `$PSCRATCH` and move keepers to CFS before the purge. Run
`scripts/check_quota.sh` before large writes. Avoid `find`/`ls -R` over large
CFS trees. Details: `references/filesystems.md`.

## DESI environments

```bash
source /global/cfs/cdirs/desi/software/desi_environment.sh main   # or a tag, e.g. 26.9
```

Other stacks, versions, and how to install extra packages without breaking
the shared stack: `references/environments.md`.

To list DESI spectroscopic productions, their release status and zcatalog
versions, run `scripts/desi_prods.sh`. For which release to use, follow the
`desi-data-access` skill.

## Common gotchas

1. Omitting `-A` uses the user's default account, which may not be `desi`.
   No `_g` suffix is needed for GPU jobs (since 2022-06-06); see
   `references/gotchas.md`.
2. Bare `python` in `sbatch` uses one node; multi-node needs `srun` plus MPI.
3. `$HOME` runs out of inodes before bytes: "No space left on device" with
   free space usually means inodes.
4. Modules loaded at submit time are not a reliable job environment:
   `module load` inside the job script.
5. `preempt`/`overrun` jobs can restart: use `--open-mode=append` and
   checkpoints.
6. Compute nodes have outbound internet, but pre-stage data and environments.

The long tail: `references/gotchas.md`. Git and GitHub on the cluster
(including confirming before any push): `references/git-on-nersc.md`.

## Bundled scripts

| Script | What it does |
|---|---|
| `scripts/where_am_i.sh` | Login vs compute, `$NERSC_HOST`, allocation, accounts and QOS. Run first. |
| `scripts/check_quota.sh` | `myquota` plus CFS project quotas. Run before large writes. |
| `scripts/desi_prods.sh` | DESI productions on disk with release status and zcatalog versions. |

## When you're not sure

- Docs: <https://docs.nersc.gov/> · status: <https://www.nersc.gov/live-status/motd/>
- Accounts and allocations: <https://iris.nersc.gov>
- Help: <https://help.nersc.gov>
- DESI data model: <https://desidatamodel.readthedocs.io>
