import sys
import logging

from hapiclient import hapitime2datetime

# Change INFO to WARNING or ERROR to suppress logging messages in this script
logging.basicConfig(level=logging.INFO)

import pickle as pickle
with open('hapicache/availability.pkl', 'rb') as f:
    datasets = pickle.load(f)

# Several students put the info in datasets into a Pandas DataFrame.
# This is great idea!.
if False:
    import pandas
    df = pandas.DataFrame(datasets)
    display(df)

# Create table
n = 0
datasets.reverse()
table = []
for idx, dataset in enumerate(datasets):
    # Pad ids. Assumes max id length is 14 chars.
    id = datasets[idx]["id"]
    idp = '{0:15s}'.format(id)
    line = f'{idp}  {datasets[idx]["startDate"]}  {datasets[idx]["stopDate"]}'
    print(line)

