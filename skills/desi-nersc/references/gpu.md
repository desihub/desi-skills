# NERSC GPU specifics (current system: Perlmutter)

Perlmutter's GPU nodes have **4× NVIDIA A100** + 1× AMD Milan CPU + 256 GB DDR4. There are two A100 variants: 40 GB (most nodes) and 80 GB HBM (256 nodes). Most jobs don't care; ML training that's HBM-bound does.

Reference documentation: <https://docs.nersc.gov/systems/perlmutter/running-jobs/>.

## Constraints

| Want | `-C` value |
|---|---|
| Any GPU node                  | `gpu` |
| 80 GB A100 only               | `gpu&hbm80g` |
| (Don't pin GPU model)         | `gpu` (the scheduler chooses) |

## Allocation patterns

```bash
# 1 node, all 4 GPUs, interactive (whole node, up to 4 h)
salloc -C gpu -N 1 --gpus-per-node=4 -c 128 -t 4:00:00 -A <account> -q interactive

# Multi-node multi-GPU (data-parallel): one rank per GPU
sbatch -C gpu -N 4 --ntasks-per-node=4 --gpus-per-task=1 \
       -c 32 -t 12:00:00 -A <account> -q regular myjob.sbatch

# 1 GPU for an hour, interactive (part of a node; cheaper than a whole node)
salloc -C gpu -q shared_interactive -G 1 -c 32 -t 1:00:00 -A <account>

# Quick test: debug is whole-node and at most 30 min
salloc -C gpu -N 1 --gpus-per-node=4 -t 30 -A <account> -q debug
```

## CPU/GPU ratio

GPU host CPU = one AMD Milan, 64 physical / 128 logical CPUs (`-c` counts logical CPUs).
NERSC's rule: `-c = 2*floor(64/tasks_per_node)`. One rank per GPU is `--ntasks-per-node=4 -c 32 --gpus-per-task=1`.
A `shared` job with 1 GPU gets 32 logical CPUs; with 2 GPUs, 64.

## GPU-aware MPI

```bash
export MPICH_GPU_SUPPORT_ENABLED=1
```

Set this when you want to pass GPU pointers directly to `MPI_Send`/`MPI_Recv`. Without it, GPU-buffer MPI calls silently corrupt or crash. The Cray MPICH on Perlmutter supports it; mainline OpenMPI does not — check `mpicc --version`.

## NCCL

For PyTorch/DDP and similar, use NCCL over Slingshot. NERSC's advice is to
use their NCCL build rather than hand-set `NCCL_*` variables:

```bash
module load pytorch          # NERSC's PyTorch module already loads a matching nccl
module load nccl             # if you built your own PyTorch/JAX env (module avail nccl)
```

In a Shifter/podman container, use the `nccl-plugin` module or image instead
(see NERSC's PyTorch page). Copy-pasted `NCCL_SOCKET_IFNAME`/`NCCL_IB_*`
settings from other clusters can make multi-node jobs slower or hang; leave
them unset unless NERSC's docs say otherwise.
Source: <https://docs.nersc.gov/machinelearning/pytorch/>.

## Common mistakes

- Adding `_g` to the account is no longer needed (since June 2022); use the same `-A` as for CPU jobs.
- `--gpus=4` without `-N 1` → can spread across nodes unpredictably. Use `--gpus-per-node=4`.
- One rank, 4 GPUs, no model parallelism → CUDA device 0 only; the other 3 idle. Either set `CUDA_VISIBLE_DEVICES` per rank or use `--gpus-per-task`.
- `torch.cuda.is_available()` returning True does not mean you are on a compute node: Perlmutter login nodes have an A100 too, shared by every user. Don't train or benchmark there; check `$SLURM_JOB_ID` is set.
- `nvidia-smi` from inside an `sbatch` script without `srun` → shows the head node's GPUs only, not what your tasks see.

## Diagnostics

```bash
srun nvidia-smi                                        # what each rank sees
srun --gpu-bind=verbose,single:1 nvidia-smi -L         # confirm 1:1 GPU binding
sacct -j <JOBID> -o JobID,State,ExitCode,MaxRSS,Elapsed
seff <JOBID>                                           # post-hoc efficiency report
```

---
_Last verified: 2026-12-04: login-node A100 with `nvidia-smi`; debug 1 h rejected, 30 min and the multi-node example accepted by `sbatch --test-only`. 2026-12-03: node specs (4x A100, 1,536 nodes with 40 GB and 256 with 80 GB HBM, 256 GB DDR4) against docs.nersc.gov/systems/perlmutter/architecture/; QOS names and `-c` per GPU with `sbatch --test-only`._
