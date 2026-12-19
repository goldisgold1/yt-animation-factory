# DC-03 footage and 3D data candidates (2026-12-19)

Downloaded and logged (06-LICENSE-MANIFEST.json, episode DC-03): 16 New Horizons Photojournal images and 2 NASA
animations in `studio/public/spacerace_assets/dc03_pluto/` (PIA21863 flyover mp4 is 138 MB: keep out of git).

For the look kit (Blender hero globe and cutaway), fetch on Colab directly, not on the owner's PC:
- USGS Pluto New Horizons LORRI MVIC global mosaic, 300 m/pixel, 8-bit GeoTIFF, 296 MB:
  https://planetarymaps.usgs.gov/mosaic/Pluto_NewHorizons_Global_Mosaic_300m_Jul2017_8bit.tif
  (product page https://astrogeology.usgs.gov/search/map/pluto_new_horizons_lorri_mvic_global_mosaic_300m).
  Simple cylindrical, planetographic, longitude 0 to 360 positive east, latitude -90 to 90. The far side and the south
  were seen at low resolution or not at all: frame shots on the encounter hemisphere (the heart). Licence line not shown
  on the page; USGS and NASA work is generally public domain: confirm on the page in a browser before publishing.
- Global DEM: the USGS DEM page could not be read by the fetcher (403); check it in a browser.
