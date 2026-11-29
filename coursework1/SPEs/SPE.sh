#!/bin/bash
# ======================
# SPE.sh
# ======================
#SBATCH --job-name=SPE
#SBATCH --partition=teach_cpu
#SBATCH --account=phys040684
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=1
#SBATCH --time=0:1:0
#SBATCH --mem=500M
#SBATCH --output=SPEs/logs/slurm-%j.out
#SBATCH --error=SPEs/logs/slurm-%j.err

# Load modules required for runtime
source ~/initMamba.sh
mamba activate euclid

# Changes directory to project one
cd /user/home/nu23680/data-intensive-physics/coursework1

# Run programmes
python SPEs/SPE.py