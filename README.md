# silicon-nitride-colour
Quick script for getting the colour-thickness relationship of Silicon Nitride on a Silicon wafer.

![Predicted colour of Si3N4 on Si from 0 to 800 nm](fig1_colour_map_sRGB.png)

## How it works
1. The script loads silicon n and k and Si₃N₄ n from the two CSVs, and interpolates them to a 1 nm grid from 360 to 830 nm.
2. It computes the normal-incidence reflectance of air / Si₃N₄ / Si for every thickness from 0 to 800 nm, in 0.5 nm steps.
3. It takes each reflectance spectrum illuminated by the CIE D65 illuminant and uses the CIE 1931 2° colour-matching functions to get the XYZ tristimulus values.
4. It converts the XYZ values to sRGB and clips colours outside the sRGB gamut.

## Run it
```
pip install numpy scipy matplotlib colour-science
python silicon_nitride_colour.py
```
Run it from this folder so it can find the CSVs. It saves `fig1_colour_map_sRGB.png`.

## Assumptions
- Light hits the wafer straight on, and the film is smooth and uniform
- The film has the index of stoichiometric LPCVD Si₃N₄
- Out-of-gamut colours are clipped, and displayed colours are only as good as the monitor's calibration

## Data
- `Franta-25C.csv`: crystalline silicon at 25 °C, Franta et al. (2017), from [refractiveindex.info](https://refractiveindex.info/?shelf=main&book=Si&page=Franta-25C)
- `Luke.csv`: Si₃N₄, Luke et al. (2015), from [refractiveindex.info](https://refractiveindex.info/?shelf=main&book=Si3N4&page=Luke)
- CIE 1931 2° colour-matching functions and illuminant D65: built into [colour-science](https://www.colour-science.org/)
