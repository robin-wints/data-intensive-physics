"""
Based on structure and implementation described in features.ipynb
"""
import os
from pathlib import Path
from astropy.io import fits
import json

def get_metadata(feature_list):
    """
    feature_list = list of tuples, where each tuple is (feature_col_name, role)
    """
    # Start with identifiers for tabular fits files, identifier name for each HDU (some HDUs actually have '' names)
    metadata = {
        'MER_FINAL-CAT': ['CATALOG'],
        'MER_FINAL-CUTOUTS': ['CUTOUTS'],
        'MER_FINAL-MORPH': ['MORPHOLOGY'],
        'PHZCAT': ['PHOTOZ', 'ZERO_POINT'],
        'STARSED': ['STARSED'],
        'GALAXYSED': ['GALAXYSED'],
        'SPE_WIDE-CAT-LIN': ['LINE_FEATURES', 'ATOMIC_INDICES', 'MOLECULAR_INDICES', 'CONTINUUM_FEATURES'],
        'SPE_WIDE-CAT-MOD': ['LINES', 'GALAXY', 'STAR', 'QSO'],
        'SPE_WIDE-CAT-Z': ['QUALITY', 'CLASSIFICATION', 'GALAXY', 'STAR', 'QSO']
    }
    for identifier, _ in metadata.items():
        hdus_info = {}
        path = str(list(Path('data/').glob(f'*{identifier}*'))[0])

        with fits.open(path, memmap=True) as hdus:
            for i, hdu in enumerate(hdus):
                # Two cases. One when the hdu does have a name and one where it doesn't.
                if hdu.name == '':
                    # Just use the identifier defined in metadata as hdu has no given name.
                    features = {}
                    for feature in feature_list:
                        if feature[0] in hdu.columns.names:
                            features[feature[0]] = {
                                'role': feature[1]
                                #dtype ?
                            }
                    hdus_info[metadata[identifier][0]] = {
                        'hdu_name': hdu.name,
                        'hdu_index': i,
                        'features': features
                    }
                else:
                    match = next((name for name in metadata[identifier] if name in hdu.name), None)
                    if match is not None:
                        features = {}
                        for feature in feature_list:
                            if feature[0] in hdu.columns.names:
                                features[feature[0]] = {
                                    'role': feature[1]
                                    #dtype ?
                                }
                        hdus_info[match] = {
                            'hdu_name': hdu.name,
                            'hdu_index': i,
                            'features': features
                        }
                
        metadata[identifier] = {
            'path': path,
            'hdus': hdus_info
        }
    return metadata

# Feature list from json file saved in features.ipynb
with open('features/features.json', 'r') as f:
    feature_list = json.load(f)

# Obtain and organise metadata
metadata = get_metadata(feature_list)

# Write to json file
with open('features/tabular_metadata.json', 'w') as f:
    json.dump(metadata, f, indent=4)

"""
Image metadata much simpler. 
Can tell from photo_MERs/cutouts.py that all that is required is the 
RA and DEC of all four corners of the cutout.
Manually make this json file
"""