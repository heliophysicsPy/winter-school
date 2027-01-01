from hapiclient import hapi

server     = 'https://vires.services/hapi'
dataset    = 'SW_OPER_MAGA_LR_1B'
parameters = 'B_NEC'
start      = '2025-10-25T00:00:00Z'
stop       = '2025-10-25T01:00:00Z'
opts       = {'usecache': True, 'logging': False, 'cachedir': './hapicache'}

data, meta = hapi(server, dataset, parameters, start, stop, **opts)

from matplotlib import pyplot as plt
from hapiclient import hapitime2datetime

time_name = meta['parameters'][0]['name']
parameter1_name = meta['parameters'][1]['name']
# Convert data['Time'] elements to Python datetime objects
# Note the difference in tick labels when datetimes are used
plt.figure()
plt.ylabel(parameter1_name)
plt.xlabel('Time (UTC)')
plt.plot(hapitime2datetime(data[time_name]),data[parameter1_name],label=['North', 'East', 'Center'])
plt.gcf().autofmt_xdate()
plt.title('Mag Vector with Time as datetimes')
plt.legend()
