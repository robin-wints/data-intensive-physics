#!/bin/bash
# ======================
# metadata.sh
# ======================
#SBATCH --job-name=metadata
#SBATCH --partition=teach_cpu
#SBATCH --account=phys040684
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=1
#SBATCH --time=0:10:0
#SBATCH --mem=500M
#SBATCH --output=features/logs/slurm-%j.out
#SBATCH --error=features/logs/slurm-%j.err

# Load modules required for runtime
source ~/initMamba.sh
mamba activate euclid

# Changes directory to project one
cd /user/home/nu23680/data-intensive-physics/coursework1

# Run programmes
python features/metadata.py