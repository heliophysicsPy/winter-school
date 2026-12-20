from hapiclient import hapi

server     = 'https://hapi-server.org/servers/SSCWeb/hapi'
dataset    = 'moon'
parameters = 'Radius'
# Do not modify start/stop. See note above.
# HAPI stop dates/times are inclusive, so first returned timestamp could be on start.
start      = '2022-01-01T00:00:00.000Z'
# HAPI stop dates/times are exclusive, so last returned timestamp will be before stop.
stop       = '2022-01-10T00:00:00.000Z' 
opts       = {'logging': False, 'usecache': True, 'cachedir': './hapicache'}

data, meta = hapi(server, dataset, parameters, start, stop, **opts);

import numpy as np
print("Mean radius: ", np.mean(data["Radius"]))

