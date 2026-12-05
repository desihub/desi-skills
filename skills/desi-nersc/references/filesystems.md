# NERSC filesystems

NERSC's current flagship (Perlmutter) mounts several distinct tiers; using the wrong one is the most common cause of mysterious slowness, lost work, or lockouts. Quick decision tree:

- **Editing code, configs, dotfiles, small notebooks** → `$HOME`.
- **Big intermediate I/O, training data, sim outputs, checkpoints** → `$PSCRATCH`.
- **Project-shared data you want to keep** → CFS (`/global/cfs/cdirs/<project>`).
- **Shared software / conda envs / packages many users import** → `/global/common/software/<project>`.
- **Per-job temp** → `$TMPDIR`.

Reference documentation: [NERSC Filesystems](https://docs.nersc.gov/filesystems/).

## The tiers in detail

### `$HOME` = `/global/homes/<l>/<user>` (also reachable as `/global/u2/...`)

- 40 GB / 1M inodes per user.
- GPFS with snapshots and offsite tape backup. Recoverable if you `rm` something important.
- **Slow under heavy concurrent metadata load.** Don't write logs from a 1000-rank job here.
- Inode pressure from pip/conda caches is the typical failure mode — the byte quota will look fine while writes fail.
- Persistent: never purged.

### `$PSCRATCH` (alias `$SCRATCH`) = `/pscratch/sd/<l>/<user>`

- 20 TB / 10M inodes per user (check `myquota`); you may exceed it by up to 10 TB for 24 h (`showquota --grace`).
- Lustre. Built for big parallel I/O. The right place for HDF5/FITS sim outputs, training datasets, intermediate artifacts.
- **Purged after inactivity.** Currently any file not *accessed* (`atime`) within 8 weeks may be deleted when the filesystem fills; NERSC may use a longer cutoff. Check: <https://docs.nersc.gov/filesystems/perlmutter-scratch/>. Copy anything you need to keep to CFS or HPSS. `myquota` shows the policy in effect.
- Stripe count can matter for very large files (`lfs setstripe` / `lfs getstripe`). For most workloads the default is fine; for >100 GB single files, increase the stripe count.

### CFS = `/global/cfs/cdirs/<project>` (Community File System)

- GPFS, durable, shared per project. Quotas are per-project, not per-user.
- Fast for streaming, slow for million-file `find`/`ls -R`.
- Each project's structure is project-defined. DESI for example uses `$DESI_ROOT/spectro/redux/<SPECPROD>/...`.
- `prjquota <project>` shows the project's quota.
- Some projects have writable user areas at `/global/cfs/cdirs/<project>/users/<user>/`. These are persistent and are the right home for "outputs I want to keep but don't fit in $HOME."

### Read-only CFS = `/dvs_ro/cfs/cdirs/<project>` (Read-only Community File System)

- Read-only mount of CFS, with aggressive caching on compute nodes.
- Use this when reading inputs from CFS.
- Especially beneficial when the same file is read multiple times, e.g. by multiple ranks in a distributed job.
- Do not use when reading, updating, then reading again. The second read may get the pre-updated version from the cache. Use CFS instead.
- Safe to use if writing once and then reading multiple times, even within the same job.

### `/global/common/software/<project>`

- Read-only on compute nodes (nominally writable from login from project members).
- Optimized for many small reads — perfect for conda/venv environments. Activating a 200-MB env from `$HOME` can take seconds; from `/global/common/software` it's near-instant.
- The right place to install shared Python/conda environments your group will use.

### `$TMPDIR`

- Per-job, per-node. Auto-cleaned when the job ends.
- Small, and may be RAM-backed (it then counts against job memory). Don't write multi-GB outputs here. Check: `df -h $TMPDIR` inside a job; <https://docs.nersc.gov/filesystems/>.
- Best for ephemeral workspaces (untar, sort, etc.).

## Common mistakes

- Writing checkpoints to `$HOME` from a multi-node training job → inode exhaustion within a week.
- Putting a conda env on `$PSCRATCH` → the env itself gets purged.
- Trying to share something between two users via `$HOME` → the *other* user can't read it. Use CFS or `/global/common/software/<project>`.
- Big `find /global/cfs/...` → CFS metadata server pressure for *everyone* on the project. Use Globus/`tar` for bulk operations.

## Useful commands

```bash
myquota                       # HOME + SCRATCH (quotas: docs.nersc.gov/filesystems/quotas/)
prjquota <project>            # CFS project
df -h $PSCRATCH               # raw filesystem
lfs quota -hu $USER $PSCRATCH # Lustre user quota detail
lfs getstripe <file>          # how is this Lustre file striped?
```

---
_Last verified: 2026-12-03: HOME 40 GB/1M and PSCRATCH 20 TB/10M with `myquota`; quotas, grace and the 8-week atime purge against docs.nersc.gov/filesystems/{quotas,perlmutter-scratch}/. `$TMPDIR` size not documented; not re-measured._
