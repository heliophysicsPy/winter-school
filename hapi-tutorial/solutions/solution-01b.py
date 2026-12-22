from hapiclient import hapi
from hapiplot import hapiplot

start      = '2021-10-25T00:00:00Z'
stop       = '2021-12-01T00:00:00Z'
server     = 'https://imag-data.bgs.ac.uk/GIN_V1/hapi'
parameters = 'Field_Vector,Field_Magnitude'

opts = {'logging': False, 'usecache': True, 'cachedir': './hapicache'}

def get_and_plot(dataset):
    data, meta = hapi(server, dataset, parameters, start, stop, **opts)
    hapiplot(data, meta)

get_and_plot("her/adjusted/PT1M/hdzf")
get_and_plot("sjg/adjusted/PT1M/hdzf")
get_and_plot("hon/adjusted/PT1M/hdzf")
get_and_plot("kak/adjusted/PT1M/hdzf")


