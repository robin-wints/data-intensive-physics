import os
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

from astropy.io import fits
import astropy.units as u
import matplotlib.pyplot as plt
import seaborn as sns
from umap import UMAP
from sklearn.preprocessing import StandardScaler
import pandas as pd
import numpy as np

def missing_data(df, output):
    # Remove columns if every entry is NaN and then drop rows with a NaN in them.
    df_clean = df.dropna(axis=1, how='all').dropna(axis=0)
    print('Before cleaning -> after cleaning')
    print('Number of columns:', len(df.columns), '->', len(df_clean.columns))
    print('Number of instances:', len(df), '->', len(df_clean))
    print('\nColumns after cleaning:',df_clean.columns)

    # Fraction of NaNs in each column
    missing_fraction = df.isna().mean()

    # NaNs plot
    fig, ax = plt.subplots(1,1,figsize=(10, 8))
    ax.bar(df.columns, missing_fraction)
    ax.set_xlabel('Column')
    ax.set_ylabel('NaN fraction')
    ax.tick_params(axis='x', rotation=90)
    fig.savefig(output, bbox_inches='tight')

path = 'data/EUC_MER_FINAL-CAT_TILE102159484-EF6D85_20241026T003047.133877Z_00.00.fits'
out_dir = 'outputs/photo_MER'
os.makedirs(out_dir, exist_ok=True)

with fits.open(path, memmap=True) as hdu:
    data = hdu[1].data
    ra = data['RIGHT_ASCENSION']
    dec = data['DECLINATION']

    # Star-gal sep and point like prob
    sg_sep = data['MAG_STARGAL_SEP']
    pl_prob = data['POINT_LIKE_PROB']

    # Fluxes object for sersic fluxes from each band (used DECAM extension for U,G,R,I,Z)
    fluxes = {
        'VIS': data['FLUX_VIS_SERSIC'],
        'Y': data['FLUX_Y_SERSIC'],
        'J': data['FLUX_J_SERSIC'],
        'H': data['FLUX_H_SERSIC'],
        'U': data['FLUX_U_EXT_DECAM_SERSIC'], 
        'G': data['FLUX_G_EXT_DECAM_SERSIC'],
        'R': data['FLUX_R_EXT_DECAM_SERSIC'], 
        'I': data['FLUX_I_EXT_DECAM_SERSIC'], 
        'Z': data['FLUX_Z_EXT_DECAM_SERSIC'] 
    }

    # Fluxes object for the VIS band. All fluxes.
    VIS_fluxes = {}
    flux_columns = [s for s in hdu[1].columns.names if ('FLUX' in s) & ('VIS' in s) & ('ERR' not in s)]
    for feature in flux_columns:
        VIS_fluxes[feature] = np.asarray(data[feature], dtype=np.float32)
    
    # Flux errors object for the VIS band.
    VIS_fluxerrs = {}
    fluxerr_columns = [s for s in hdu[1].columns.names if ('FLUXERR' in s) & ('VIS' in s)]
    for feature in fluxerr_columns:
        VIS_fluxerrs[feature] = np.asarray(data[feature], dtype=np.float32)

    # Fluxes object for an available band for different extensions etc.
    exts = {
        'DECAM1_U': np.asarray(data['FLUX_U_EXT_DECAM_1FWHM_APER'], dtype=np.float32),
        'LSST1_U': np.asarray(data['FLUX_U_EXT_LSST_1FWHM_APER'], dtype=np.float32),
        'MEGACAM1_U': np.asarray(data['FLUX_U_EXT_MEGACAM_1FWHM_APER'], dtype=np.float32),
        'JPCAM1_G': np.asarray(data['FLUX_G_EXT_JPCAM_1FWHM_APER'], dtype=np.float32),
        'PANSTARRS1_I': np.asarray(data['FLUX_I_EXT_PANSTARRS_1FWHM_APER'], dtype=np.float32),
        'HSC1_G': np.asarray(data['FLUX_G_EXT_HSC_1FWHM_APER'], dtype=np.float32)
    }

# Sky Density plot
fig, ax = plt.subplots(1,1,figsize=(10,8))
hb = ax.hexbin(ra, dec, bins='log')
ax.set_xlabel('RA (deg)')
ax.set_ylabel('Dec (deg)')
fig.colorbar(hb, ax=ax, label='log(count)')
ax.set_title('HexBin Sky Density Plot')
fig.savefig(os.path.join(out_dir, 'hexbin_skyplot.png'), bbox_inches='tight')

# KDE Sky Density Plot
fig, ax = plt.subplots(1,1,figsize=(10, 8))
sns.kdeplot(
    x=ra,
    y=dec,
    fill=True,
    cmap='viridis',
    cbar=True,
    ax=ax
)
ax.set_xlabel('RA (deg)')
ax.set_ylabel('Dec (deg)')
ax.set_title('KDE Sky Density Plot')
fig.savefig(os.path.join(out_dir, 'kde_skyplot.png'), bbox_inches='tight')

# Star-Galaxy Separation vs Point-Like Probability
fig, ax = plt.subplots(1,1,figsize=(10, 8))
ax.scatter(sg_sep, pl_prob, s=2, alpha=0.1)
ax.set_xlabel('Star-Galaxy Separation')
ax.set_ylabel('Point-Like Probability')
fig.savefig(os.path.join(out_dir, 'sg_sepVSpl_prob.png'), bbox_inches='tight')

# Missing data in fluxes, VIS fluxes, VIS fluxerrs and U extensions
print('Sersic fluxes for each band.')
missing_data(pd.DataFrame(fluxes), os.path.join(out_dir, 'color_index', 'flux_nans.png'))
print('\nVIS fluxes.')
missing_data(pd.DataFrame(VIS_fluxes), os.path.join(out_dir, 'color_index', 'VIS-flux_nans.png'))
print('\nVIS flux errors.')
missing_data(pd.DataFrame(VIS_fluxerrs), os.path.join(out_dir, 'color_index', 'VIS-fluxerr_nans.png'))
print('\nSingle band fluxes for different extensions.')
missing_data(pd.DataFrame(exts), os.path.join(out_dir, 'color_index', 'extension_nans.png'))

# Remove zero or negative fluxes to calc magnitudes.
# These are necessarily bad mesaurements but could be examples 
# of very faint sources being less than the background,
# so flux is negative if background is accounted for. 
mask = (
    (fluxes['VIS'] > 0) &
    (fluxes['Y'] > 0) &
    (fluxes['J'] > 0) &
    (fluxes['H'] > 0)
)

# Magnitudes
VIS = (fluxes['VIS'][mask]* u.uJy).to(u.ABmag)
Y = (fluxes['Y'][mask]* u.uJy).to(u.ABmag)
J = (fluxes['J'][mask]* u.uJy).to(u.ABmag)
H = (fluxes['H'][mask]* u.uJy).to(u.ABmag)

# Colour Index Information
types = [
    ('VIS-Y', (VIS, Y)),
    ('VIS-J', (VIS, J)),
    ('VIS-H', (VIS, H)),
    ('Y-J', (Y, J)),
    ('Y-H', (Y, H)), 
    ('J-H', (J, H))
]

colors = {}
for t in types:
    colors[t[0]] = t[1][0] - t[1][1]

# VIS-Y vs J-H plot
fig, ax = plt.subplots(1,1,figsize=(10, 8))
ax.scatter(colors['VIS-Y'], colors['J-H'], s=3, alpha=0.25)
ax.set_xlabel('VIS-Y colour index')
ax.set_ylabel('J-H colour index')
fig.savefig(os.path.join(out_dir, 'color_index', 'vis_yVSj_h.png'), bbox_inches='tight')

# Umap on color information
reducer = UMAP()
scaled_colors = StandardScaler().fit_transform(pd.DataFrame(colors))
embedding = reducer.fit_transform(scaled_colors)

# Plot
fig, ax = plt.subplots(1,1,figsize=(10, 8))
ax.scatter(embedding[:, 0], embedding[:, 1], s=3, alpha=0.25)
ax.set_xlabel('UMAP dim 1')
ax.set_ylabel('UMAP dim 2')
ax.set_title('UMAP Embedding of the Colour Index Information')
fig.savefig(os.path.join(out_dir, 'color_index', 'umap.png'), bbox_inches='tight')

