import os 
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

from astropy.io import fits 
import matplotlib.pyplot as plt
import numpy as np

path = 'data/EUC_SPE_WIDE-CAT-LIN-102159484_N_20241110T054343.637093Z_00.00.fits'
out_dir = 'outputs/SPE'
os.makedirs(out_dir, exist_ok=True)

with fits.open(path, memmap=True) as hdu:
    cat = hdu[1].data 
    line_names, counts = np.unique(cat['SPE_LINE_NAME'], return_counts=True)
    fluxes_GF = cat['SPE_LINE_FLUX_GF'] # Gaussian fitting fluxes
    fluxes_DI = cat['SPE_LINE_FLUX_DI'] # Direct integration fluxes
    wavelengths  = cat['SPE_LINE_CENTRAL_WL_GF']
    SNRs = cat['SPE_LINE_SNR_GF']
    

# Most common spectral lines
# Turn out, all have the same count. ?
# Likely to do with spectral line fitting procedure. 
mask = counts>10_000
fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.bar(line_names[mask], counts[mask])
ax.tick_params(axis='x', rotation=90)
ax.set_xlabel('Spectral Line Name')
ax.set_ylabel('Count')
ax.set_ylim(77_040, 77_046)
fig.savefig(os.path.join(out_dir, 'common_lines_bar.png'), bbox_inches='tight')

# Rarer spectral lines
fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.bar(line_names[~mask], counts[~mask])
ax.tick_params(axis='x', rotation=90)
ax.set_xlabel('Spectral Line Name')
ax.set_ylabel('Count')
fig.savefig(os.path.join(out_dir, 'rare_lines_bar.png'), bbox_inches='tight')

# There seems to be two populations in every histogram. 
# Likely these are the common spectral lines which dominate
# And then the rarer ones. Split up to inspect each visually

# Central wavelength histograms
fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.hist(wavelengths, bins=100)
ax.set_xlabel('Central Wavelength')
ax.set_ylabel('Number')
fig.savefig(os.path.join(out_dir, 'wavelengths_hist.png'), bbox_inches='tight')

fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.hist(wavelengths[(-99.2<wavelengths) & (wavelengths<-98.8)], bins=100)
ax.set_xlabel('Central Wavelength')
ax.set_ylabel('Number')
fig.savefig(os.path.join(out_dir, 'wavelengths_-99-2_-98-8_hist.png'), bbox_inches='tight')

fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.hist(wavelengths[(12000<wavelengths) & (wavelengths<19000)], bins=100)
ax.set_xlabel('Central Wavelength')
ax.set_ylabel('Number')
fig.savefig(os.path.join(out_dir, 'wavelengths_12000_19000_hist.png'), bbox_inches='tight')

# Flux distribution
log_flux_GF = np.log10(fluxes_GF[fluxes_GF>0])
fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.hist(log_flux_GF, bins=100)
ax.set_xlabel('Gaussian Fitting Flux')
ax.set_ylabel('Number')
fig.savefig(os.path.join(out_dir, 'log_flux_hist.png'), bbox_inches='tight')

fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.hist(log_flux_GF[(-20<log_flux_GF) * (log_flux_GF<-13)], bins=100)
ax.set_xlabel('Gaussian Fitting Flux')
ax.set_ylabel('Number')
fig.savefig(os.path.join(out_dir, 'log_flux_-20_-13_hist.png'), bbox_inches='tight')

fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.hist(log_flux_GF[(-10<log_flux_GF) & (log_flux_GF<-6)], bins=25)
ax.set_xlabel('Gaussian Fitting Flux')
ax.set_ylabel('Number')
fig.savefig(os.path.join(out_dir, 'log_flux_-10_-6_hist.png'), bbox_inches='tight')

# GF flux vs DI flux
fig, ax = plt.subplots(1,1,figsize=(10,8))
hb = ax.hexbin(fluxes_GF, fluxes_DI, bins='log')
fig.colorbar(hb, ax=ax, label='log(count)')
ax.set_xlabel('Gaussian Fitting Flux')
ax.set_ylabel('Direct Integration Flux')
fig.savefig(os.path.join(out_dir, 'GF_vs_DI_flux_hexbin.png'), bbox_inches='tight')

# SNR distribution
fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.hist(SNRs, bins=100)
ax.set_xlabel('Signal-to-noise ratio')
ax.set_ylabel('Number')
fig.savefig(os.path.join(out_dir, 'SNRs_hist.png'), bbox_inches='tight')

fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.hist(SNRs[(-100<SNRs) & (SNRs<-90)], bins=100)
ax.set_xlabel('Signal-to-noise ratio')
ax.set_ylabel('Number')
fig.savefig(os.path.join(out_dir, 'SNRs_-100_-90_hist.png'), bbox_inches='tight')

fig, ax = plt.subplots(1,1,figsize=(10,8))
ax.hist(SNRs[(-10<SNRs) & (SNRs<10)], bins=100)
ax.set_xlabel('Signal-to-noise ratio')
ax.set_ylabel('Number')
fig.savefig(os.path.join(out_dir, 'SNRs_-10_10_hist.png'), bbox_inches='tight')
