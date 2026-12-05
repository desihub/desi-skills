# Modules and Python environments at NERSC

## DESI pre-built environments

Environment used by the DESI data team:

```bash
source /global/cfs/cdirs/desi/software/desi_environment.sh VERSION
```

`VERSION` is `main` (updated nightly), a release tag such as `26.9`, or a
production alias such as `iron` or `fuji` (the software used for that
production). List the options with:

```bash
ls /global/common/software/desi/${NERSC_HOST}/desiconda/startup/modulefiles/desimodules
```

Environment used by some DESI science working groups:

```bash
source /global/common/software/desi/users/adematti/cosmodesi_environment.sh main
ls /global/common/software/desi/users/adematti/${NERSC_HOST}/cosmodesiconda/startup/modulefiles/cosmodesimodules/
```

## Installing extra packages

NERSC uses Cray's `module` system (Lmod): `module avail`, `module spider X`,
`module load X`. Do not `pip install` into a system Python or with `--user`;
make a venv or conda env.

```bash
# Personal conda env in your DESI CFS user area
module load python
mamba create -p /global/cfs/cdirs/desi/users/$USER/envs/<name> python=3.12
source activate /global/cfs/cdirs/desi/users/$USER/envs/<name>

# Or a venv (lighter), also in your DESI CFS user area (not $HOME)
python -m venv /global/cfs/cdirs/desi/users/$USER/venvs/<name>
source /global/cfs/cdirs/desi/users/$USER/venvs/<name>/bin/activate
```

- Do not put environments on `$PSCRATCH`: they get purged.
- For MPI jobs on 10 or more nodes, request space in
  `/global/common/software/desi/users/$USER/envs/`. It is faster for imports
  but has a small quota shared by all DESI users.
- After activation check `echo $PYTHONPATH`: a `PYTHONPATH` set in
  `~/.bashrc` is prepended to every Python and silently overrides env installs.
- `module load` inside the sbatch script, not only in the submitting shell.

More module and Python edge cases: `gotchas.md`.

---
_Last verified: 2026-12-03 (moved from SKILL.md; paths checked with `ls`)._
