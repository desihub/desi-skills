# Credits

## desi-nersc

This skill was originally developed by Doug Finkbeiner (Anthropic, Harvard)
using Claude Code reading [NERSC](https://docs.nersc.gov) and
[DESI](https://data.desi.lbl.gov/doc) documentation. It has been edited
by Stephen Bailey as part of ingesting into the desi-skill repository. The
primary changes from the original are

  * Focus on NERSC usage; DESI-specific information is covered by other skills.
  * Do not recommend using srun for everything. It is required for MPI but not
    needed for non-MPI jobs, and it can be problematic for Python multiprocessing.
