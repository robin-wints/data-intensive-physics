import os 
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

from astropy.io import fits
import matplotlib.pyplot as plt
from seaborn import kdeplot
import numpy as np

path = 'data/EUC_PHZ_PHZCAT__20241120T003850.158262Z_00.00.fits'
out_dir = 'outputs/photoz_PHZ'
os.makedirs(out_dir, exist_ok=True)

with fits.open(path, memmap=True) as hdu:
    data = hdu[1].data
    z_median = data['PHZ_MEDIAN']
    int_90 = data['PHZ_90_INT']
    mode1_area = data['PHZ_MODE_1_AREA']
    mode2_area = data['PHZ_MODE_2_AREA']

    idxs = np.random.randint(len(data), size=4)
    z_PDFs = data['PHZ_PDF'][idxs]

    classes, cls_counts = np.unique(data['PHZ_CLASSIFICATION'], return_counts=True)

    zp_data = hdu[2].data
    filter = zp_data['FILTER']
    crtn = zp_data['CORRECTION']


# Median redshift distribution
fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.hist(z_median, bins=100)
ax.set_xlabel('Median Photometric Redshift')
ax.set_ylabel('Count')
fig.savefig(os.path.join(out_dir, 'z_hist.png'), bbox_inches='tight')

# 90% confidence interval width distribution
# Like uncertainty 
width_90 = int_90[:,1]-int_90[:,0]
fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.hist(width_90, bins=100)
ax.set_xlabel('90% Confidence Interval Width')
ax.set_ylabel('Count')
fig.savefig(os.path.join(out_dir, '90_width.png'), bbox_inches='tight')

# Median redshift vs uncertainty
fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.scatter(z_median, width_90, s=1, alpha=0.5)
ax.set_xlabel('Median Photometric Redshift')
ax.set_ylabel('90% Confidence Interval Width')
fig.savefig(os.path.join(out_dir, 'z_vs_width.png'), bbox_inches='tight')

# KDE z vs uncertainty
fig, ax = plt.subplots(1,1,figsize=(10, 8))
kdeplot(
    x=np.asarray(z_median, dtype=np.float32),
    y=np.asarray(width_90, dtype=np.float32),
    fill=True,
    cmap='viridis',
    cbar=True,
    ax=ax
)
ax.set_xlabel('Median Photometric Redshift')
ax.set_ylabel('90% Confidence Interval Width')
fig.savefig(os.path.join(out_dir, 'z_vs_width_KDE.png'), bbox_inches='tight')

# Mode Area Distributions
fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.hist(mode1_area, bins=100)
ax.set_xlabel('Redshift Mode 1 Area')
ax.set_ylabel('Count')
fig.savefig(os.path.join(out_dir, 'mode1_hist.png'), bbox_inches='tight')

fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.hist(mode2_area, bins=100)
ax.set_xlabel('Redshift Mode 2 Area')
ax.set_ylabel('Count')
fig.savefig(os.path.join(out_dir, 'mode2_hist.png'), bbox_inches='tight')

# Redshift PDF plots
x = np.linspace(0, 6, 601)
fig, axs = plt.subplots(2, 2, figsize=(12, 12))
for ax, z_PDF in zip(axs.ravel(), z_PDFs):
    ax.plot(x, z_PDF)
    ax.set_xlabel('Redshift (Arbitrary Units)')
    ax.set_ylabel('Value')
    ax.grid(True)
fig.suptitle('Redshift PDFs for Four Random Objects', fontsize=20, y=0.95) 
fig.savefig(os.path.join(out_dir, 'z_PDFs.png'), dpi=300, bbox_inches='tight')

# Class distributions
# Can't find what these numbers correspond to 
# No classification ID tags in any of the fits files or headers 
# that could be for this
fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.bar(classes, cls_counts)
ax.set_xlabel('Classifications')
ax.set_xticks(classes)
ax.set_ylabel('Count')
fig.savefig(os.path.join(out_dir, 'classes_hist.png'), bbox_inches='tight')

# Zero point corrections
fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.bar(filter, crtn)
ax.tick_params(axis='x', rotation=90)
ax.set_xlabel('Filter')
ax.set_ylabel('Correction')
fig.savefig(os.path.join(out_dir, 'zero_point_bar.png'), bbox_inches='tight')
