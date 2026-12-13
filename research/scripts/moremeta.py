from geosources import *
q={'cloud_cmap.xml':'https://gibs.earthdata.nasa.gov/colormaps/v1.3/MODIS_Aqua_Cloud_Fraction_Day.xml','cloud_cmap2.xml':'https://gibs.earthdata.nasa.gov/colormaps/v1.3/MODIS_Cloud_Fraction.xml','granule_meta.xml':'https://gibs.earthdata.nasa.gov/wms/epsg4326/best/?request=GetMetadata&layer=MODIS_Aqua_Cloud_Fraction_Day','wmts.xml':'https://gibs.earthdata.nasa.gov/wmts/epsg4326/best/1.0.0/WMTSCapabilities.xml'}
batch(q,3)
