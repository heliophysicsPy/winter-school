from hapiclient import hapi
from hapiplot import hapiplot

server     = 'https://cdaweb.gsfc.nasa.gov/hapi'
start      = '2021-10-25T00:00:00Z'
stop       = '2021-12-01T00:00:00Z'
opts       = {'logging': False, 'usecache': True, 'cachedir': './hapicache'}

# ACE Electron, Proton, and Alpha Monitor
# https://cdaweb.gsfc.nasa.gov/registry/hdp/hapi/hapiHtml.html#url=https://cdaweb.gsfc.nasa.gov/hapi&id=AC_K0_EPM
dataset    = 'AC_K0_EPM'
parameters = 'H_lo,Electron_lo,Electron_hi'
data, meta = hapi(server, dataset, parameters, start, stop, **opts)
hapiplot(data, meta);

# Add your code here

# Prob 02a #1
t=data["Time"]
n = len(t)
print(f"First time: {t[0]:<20}")
print(f"Last time:  {t[n-1]:<20}")

# Prob 02a #2

hlo_a = data["H_lo"][0]
hlo_b = data["H_lo"][n-1]
elo_a = data["Electron_lo"][0]
elo_b = data["Electron_lo"][n-1]
ehi_a = data["Electron_hi"][0]
ehi_b = data["Electron_hi"][n-1]

print("H_lo 0 and n-1",hlo_a, hlo_b)
print("E_lo 0 and n-1",elo_a, elo_b)
print("E_hi 0 and n-1",ehi_a, ehi_b)


