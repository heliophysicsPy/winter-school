# Get data for use below
from hapiclient import hapi
from hapiclient import hapitime2datetime

server     = 'http://hapi-server.org/servers/TestData2.0/hapi'
dataset    = 'dataset1'
parameters = 'scalar,vector'
start      = '1970-01-01T00:00:00Z'
stop       = '1970-01-01T00:00:10Z'
opts       = {'logging': False, 'usecache': True, 'cachedir': './hapicache'}

data, meta = hapi(server, dataset, parameters, start, stop, **opts)

import pandas

# Create DataFrame
df = pandas.DataFrame(data['vector'])

# Add column to DataFrame
df['Time'] = hapitime2datetime(data['Time'])

# Set index
df.set_index('Time', inplace=True)

df.plot()
display(df)
%matplotlib inline

# Rename columns to fix legend:
df.columns = ['N', 'E', 'C']
param=meta['parameters'][1]
p = df.plot(
    # This includes examples of other settings you can pass to Pandas
    ylabel=f"{param['name']} ({param['units']})",
    xlabel="Time (UTC)",
    title=dataset,
    legend=True,
    grid=True,
    figsize=(10, 4)
);
