# git and GitHub at NERSC

Cluster-side `git` is a high-leverage place to use an AI assistant — many DESI/cosmology users only `git` on their laptops, but the cluster has the actual data, the actual environment, and far more compute. This file covers the setup and patterns.

## One-time setup

Use this when the user has their own conda environment.
`git` is available in all environments, but `gh` (the GitHub CLI) may not be.
If `gh` is unavailable and the user cannot install it (e.g. because using a shared environment without `gh`),
instruct the user to use `git` and the GitHub web interface instead.

```bash
# GitHub CLI (may not be in default modules; install via conda if not):
gh --version || conda install -n base -c conda-forge gh

gh auth login                        # device-flow OAuth in browser
git config --global user.name  "Your Name"
git config --global user.email "you@..."
git config --global pull.rebase true
git config --global init.defaultBranch main

# SSH key for git push (the gh CLI handles HTTPS auth, but pushes go faster over SSH):
ssh-keygen -t ed25519 -C "nersc-$USER"
# paste ~/.ssh/id_ed25519.pub at https://github.com/settings/keys
ssh -T git@github.com
```

## Patterns that work well on the cluster

- **`gh pr checkout <N>`** — pull a teammate's branch and run it against real data. Closer to production than a laptop reproducer.
- **Long edit/test loops in tmux on a login node** survive SSH dropouts. (Note: tmux on login nodes is allowed; tmux on compute nodes is fine inside an `salloc` but dies with the allocation.)
- **`gh pr create --draft`** for in-progress work — keeps CI running and gives teammates something to look at.
- **`gh run watch`** to follow a CI run from the terminal instead of the GitHub UI.

## Compute-node networking

Compute nodes **do** have outbound internet (verified 2026-12-03 from an `salloc -C cpu -q interactive` node: github.com, pypi.org, data.desi.lbl.gov and docs.nersc.gov all returned HTTP 200). Check with `curl -sI https://github.com | head -1` from inside the job.

Still prefer to pre-stage environments and clones from a login node. Many simultaneous jobs fetching from PyPI or GitHub are slow, can be rate-limited, and make runs non-reproducible. Also, non-interactive jobs have no way to answer a credential prompt, so `git` over HTTPS to a private repo fails unless credentials are already stored.

## Confirmations expected

These actions affect shared state and the assistant should confirm before running, even when you're moving fast:

- `git push --force` / `--force-with-lease`
- `git push` to `main`/`master`/release branches
- `gh pr merge`, `gh pr close`
- `gh release create`
- Any `git reset --hard` in a non-throwaway worktree
- `git rebase -i` rewrites of published history

For ordinary commits, branch creates, fetches, and PR drafts: just go.

## DESI-specific: the `desihub` orgs

DESI source lives at <https://github.com/desihub>. The repos you'll touch most:

- `desispec` — pipeline.
- `desitarget` — targeting.
- `redrock` — redshift fitting.
- `desisim` — sims.
- `desisurvey` — survey strategy.
- `desidatamodel` — file specs.

`source /global/cfs/cdirs/desi/software/desi_environment.sh main` points at *installed* copies of these. For active development, clone your own and add to `PYTHONPATH` ahead of the module versions:

```bash
mkdir -p ~/dev && cd ~/dev
gh repo clone desihub/desispec
export PYTHONPATH=$HOME/dev/desispec/py:$PYTHONPATH
```

Mind the `PYTHONPATH` gotcha — the same prepend that helps you here will silently break unrelated envs later.

---
_Last verified: 2026-12-03: outbound internet from compute nodes with salloc (job 62591409). Setup commands not re-run._
