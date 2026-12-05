#!/bin/bash
# NERSC Slurm template (current system: Perlmutter). Fill in or remove every <<...>>.
#
# Submit with:    sbatch job.sbatch
# Check status:   squeue -u $USER
# Live monitor:   sqs ; or: scontrol show job <JOBID>

#SBATCH -J <<JOBNAME>>
#SBATCH -A <<ACCOUNT>>                 # ask the user; DESI collaboration default: desi. Same account for cpu and gpu (no _g).
#SBATCH -C cpu                         # `cpu` = Milan; `gpu` = Milan + 4× A100. Add `&hbm80g` to require 80 GB GPUs.
#SBATCH -q regular                     # same QOS names for cpu and gpu: debug|regular|shared|preempt (≥2 h)
#SBATCH -N 1                           # nodes
#SBATCH --ntasks-per-node=1            # MPI ranks per node
#SBATCH -c 256                         # logical CPUs per task: 2*floor(128/tasks-per-node) on cpu (256 = 1 task/node);
#                                        2*floor(64/tasks-per-node) on gpu (e.g. 4 tasks -> -c 32)
##SBATCH --gpus-per-node=4             # uncomment for GPU jobs
#SBATCH --mem=0                        # 0 = whole-node memory. For shared QOS, set explicitly.
#SBATCH -t 04:00:00                    # HH:MM:SS — always set explicitly
#SBATCH -o slurm-%x-%j.out              # in the submit dir. To use a subdir, it must exist BEFORE sbatch:
#                                        Slurm opens these files before the script runs.
#SBATCH --open-mode=append             # safe under preempt requeue
#SBATCH --mail-type=END,FAIL
##SBATCH --mail-user=<<EMAIL>>

set -eo pipefail                       # -u comes after setup, so a site script reading an unset variable cannot abort the job

# --- environment (pick one) ---
module load python
# source /global/cfs/cdirs/desi/software/desi_environment.sh <<TAG>>   # DESI stack: a tag (e.g. 26.9) or main
# conda activate /global/common/software/<project>/envs/<name>

set -u                                 # now treat unset variables as errors

# --- runtime hygiene ---
# experiment with OMP_NUM_THREADS settings; depends upon what other parallelism is used
export OMP_NUM_THREADS=1
# export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1}

# GPU jobs only:
# export MPICH_GPU_SUPPORT_ENABLED=1
# export SLURM_CPU_BIND="cores"

# --- the work ---
# Choose ONE of the following patterns (comment/uncomment as needed):
# MPI-parallelized work:
# srun -n "${SLURM_NTASKS:-1}" -c "${SLURM_CPUS_PER_TASK:-1}" --cpu-bind=cores python my-mpi-script.py "$@"
# Non-MPI work (single node):
# python my-multiprocessing-script.py "$@"
