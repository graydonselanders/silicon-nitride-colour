# -*- coding: utf-8 -*-
"""
Created on Fri Nov 20 10:30:30 2026

@author: grayd

I am really interested in the Si3N4 thickness estimation project, and since 
I have quite decent colour science experience, I figured I could make the 
theoretical colour-thickness map in advance to prove my worth and skillset.
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import CubicSpline
import colour

# colour data
# 2-degree CIE colour-matching functions
cmfs = colour.MSDS_CMFS['CIE 1931 2 Degree Standard Observer']

wl = cmfs.wavelengths
cmf = cmfs.values # columns are xbar, ybar, zbar

illum = 'D65' # standard D65 illuminant

S = colour.SDS_ILLUMINANTS[illum].copy().align(cmfs.shape).values # source


# set constants and interpolate to the wavelength grid
# genfromtxt reads the "wl,n" and "wl,k" header lines as rows of NaN
si = np.genfromtxt('Franta-25C.csv', delimiter=',')
k_start = np.flatnonzero(np.isnan(si[:, 0]))[1] # the "wl,k" line between the n and k blocks

si_n, si_k = si[1:k_start], si[k_start + 1:]
n_si = np.interp(wl, si_n[:, 0] * 1000, si_n[:, 1]) + 1j * np.interp(wl, si_k[:, 0] * 1000, si_k[:, 1])

# Si3N4: n only, a point about every 52 nm, so using smooth spline instead of linear
sin = np.genfromtxt('Luke.csv', delimiter=',', skip_header=1) 
n_film = CubicSpline(sin[:, 0] * 1000, sin[:, 1])(wl)


# thin-film reflectance: air / Si3N4 (thickness d, nm) / Si, normal incidence
def reflectance(d):
    r01 = (1 - n_film) / (1 + n_film)
    r12 = (n_film - n_si) / (n_film + n_si)
    
    phase = np.exp(2j * (2 * np.pi * n_film * d / wl)) # exp(2i*delta), delta = phase across the film
    
    r = (r01 + r12 * phase) / (1 + r01 * r12 * phase)
    return np.abs(r) ** 2

# go from spectrum to XYZ (the tristimulus values are probably the useful output of this code)
thick = np.arange(0, 800.5, 0.5) # film thicknesses, nm
weights = S[:, None] * cmf # illuminant times each CMF
k_norm = 1 / np.sum(S * cmf[:, 1]) # normalize Y channel to 1
XYZ = k_norm * reflectance(thick[:, None]) @ weights # one XYZ per thickness

# apply the sRGB matrix and transfer curve
lin = XYZ @ colour.RGB_COLOURSPACES['sRGB'].matrix_XYZ_to_RGB.T # linear RGB
clipped = np.clip(lin, 0, 1) # clip out-of-gamut colours
rgb = np.where(clipped <= 0.0031308, 12.92 * clipped, 1.055 * clipped ** (1 / 2.4) - 0.055)


# colour map in sRGB (not really useful without calibrated monitor)
fig, ax = plt.subplots(figsize=(10, 1.8))
ax.imshow(rgb[np.newaxis], extent=[0, 800, 0, 1], aspect='auto')
ax.set_yticks([])
ax.set_xlabel('Si$_3$N$_4$ thickness on Si (nm)')
ax.set_title(f'Predicted colour under {illum} light, CIE 1931 2° CMFs (sRGB)', fontsize=10)
fig.tight_layout()
fig.savefig('fig1_colour_map_sRGB.png', dpi=200)
plt.show()
