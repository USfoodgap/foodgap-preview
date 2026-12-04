# Licences and Attribution

This file covers the files published at https://www.foodgapusa.com/ (The Food Gap, United States).

## Application Code and Design

The Food Gap application code, copy, and generated share assets in this repository are project assets
for this site. Keep source-data attributions below with any public deployment or redistribution.

## MapLibre GL JS

Vendored files:

- `maplibre-gl.js`
- `maplibre-gl.css`

Version: MapLibre GL JS 4.7.1
Licence: BSD 3-Clause
Upstream licence text: `https://github.com/maplibre/maplibre-gl-js/blob/v4.7.1/LICENSE.txt`

BSD 3-Clause License

Copyright (c) 2023, MapLibre contributors

Redistribution and use in source and binary forms, with or without modification, are permitted
provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this list of conditions and
   the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice, this list of conditions
   and the following disclaimer in the documentation and/or other materials provided with the
   distribution.

3. Neither the name of MapLibre GL JS nor the names of its contributors may be used to endorse or
   promote products derived from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR
IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND
FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR
CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER
IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF
THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

## U.S. Federal Data (map layer, `data.js`)

The county data layer is built from U.S. federal public-domain sources. It is not an official product of,
and is not endorsed by, any of these agencies.

- USDA Economic Research Service, Food Access Research Atlas (2019 data): food-desert (low-income,
  low-access) tract indicators used for the custom severity index.
  `https://www.ers.usda.gov/data-products/food-access-research-atlas/`
- USDA Economic Research Service, Food Environment Atlas: grocery store counts (GROC20, 2020; GROC16, 2016
  where 2020 is missing). `https://www.ers.usda.gov/data-products/food-environment-atlas/`
- CDC / NCHS, U.S. Small-area Life Expectancy Estimates Project (USALEEP): life expectancy where available.
- U.S. Census Bureau county population estimates (mostly 2023, some 2020).
- U.S. Bureau of Labor Statistics, Consumer Expenditure Survey (2024): national food-at-home baseline used
  to model weekly grocery estimates. `https://www.bls.gov/cex/`

## U.S. Census Bureau Data (ZIP and city search)

ZIP-code and city search use files generated from public-domain U.S. Census Bureau 2020 Census products
(`zips.js`, `places.js`, `county-names.js`; the last also lists 2020 county populations used to rank search results):

- 2020 ZCTA5-to-county relationship file, `tab20_zcta520_county20_natl.txt` (county names; land-area fallback):
  `https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/`
- 2020 ZCTA5-to-block relationship file, `tab20_zcta520_tabblock20_natl.txt`:
  `https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/`
- 2020 Census Redistricting Data (P.L. 94-171) Summary File, block- and place-level geographic headers (POP100):
  `https://www2.census.gov/programs-surveys/decennial/2020/data/01-Redistricting_File--PL_94-171/`

County shares are the percent of each ZCTA's (or place's) 2020 Census population living in each county, summed
from census blocks. ZCTAs approximate USPS ZIP codes but are not identical to them; PO-box-only and some business
ZIPs have no ZCTA. Source: U.S. Census Bureau. This product uses Census Bureau data but is not endorsed or certified
by the Census Bureau. HUD-USPS ZIP crosswalk data are not used.

## OpenFreeMap / OpenMapTiles / OpenStreetMap Basemap

The remote basemap is loaded from OpenFreeMap (`https://openfreemap.org/`) using OpenMapTiles vector tiles
built from OpenStreetMap data. Required attribution is shown in the map interface:

- OpenFreeMap: `https://openfreemap.org/`
- OpenMapTiles: `https://openmaptiles.org/`
- OpenStreetMap contributors: `https://www.openstreetmap.org/copyright`

The data layer remains functional without the remote basemap.

## No Endorsement

Use of third-party data, map tiles, or software does not imply endorsement of The Food Gap by the USDA,
CDC, U.S. Census Bureau, BLS, MapLibre, OpenFreeMap, OpenMapTiles, or OpenStreetMap contributors.
