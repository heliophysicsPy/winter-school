from hapiclient import hapi, hapitime2datetime
from hapiplot import hapiplot
import numpy as np

start = '2021-10-25T00:00:00Z'
stop = '2021-12-01T00:00:00Z'
opts = {'logging': True, 'usecache': True, 'cachedir': './hapicache'}

# Get SSCWeb data
data1, meta1 = hapi('https://hapi-server.org/servers/SSCWeb/hapi',
                   'dscovr', 'X_GSE,Y_GSE,Z_GSE', start, stop, **opts)
# and plot it.
#hapiplot(data1, meta1)

# Show start time and use first time delta to get idea of cadence
t1 = hapitime2datetime(data1['Time'])
print('SSCWeb:', t1[0], (t1[1] - t1[0]).total_seconds(), 'seconds')

# Combine the three scalar arrays into one position array (km).
earth_radius_km = 6371.0
pos1 = np.column_stack([data1['X_GSE'], data1['Y_GSE'], data1['Z_GSE']]) * earth_radius_km

# Get CDAWeb data, which already has a position vector in km.
data2, meta2 = hapi('https://cdaweb.gsfc.nasa.gov/hapi',
                   'DSCOVR_ORBIT_PRE', 'GSE_POS', start, stop, **opts)
t2 = hapitime2datetime(data2['Time'])
# Show start time and cadence
print('CDAWeb:', t2[0], (t2[1] - t2[0]).total_seconds(), 'seconds')
pos2 = data2['GSE_POS']

# Show time and values from each
print("")
print("SSCWeb:", t1[0], pos1[0])
print("CDAWeb:", t2[0],pos2[0])
print("")


# If you want to compare more points:

n=15
# Compare the first n SSCWeb records with the closest CDAWeb records.
# All position vectors and distances are in km.
np.set_printoptions(precision=2, suppress=True, floatmode='fixed')
print('\nSSCWeb time | SSCWeb [X Y Z] | CDAWeb time | CDAWeb [X Y Z] | Distance (km)')
for i, t in enumerate(t1[:n]): # loop over SSCWeb data
    j = np.argmin(abs(t2 - t)) # find closest CDAWeb index
    # Do not compare records separated by more than 5 seconds.
    if abs(t2[j] - t).total_seconds() > 5:
        continue
    distance = np.linalg.norm(pos2[j] - pos1[i]) # find distance between these two points.
    print(t, pos1[i], t2[j], pos2[j], f'{distance:.2f}', sep=' | ')
