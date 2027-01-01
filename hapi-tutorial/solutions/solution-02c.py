from hapiclient import hapi, hapitime2datetime
import pandas

server     = 'https://vires.services/hapi'
dataset    = 'SW_OPER_MAGA_LR_1B'
parameters = 'F,B_NEC'
start      = '2025-10-25T00:00:00Z'
stop       = '2025-10-25T01:00:00Z'
opts       = {'logging': False, 'usecache': True, 'cachedir': './hapicache'}

data, meta = hapi(server, dataset, parameters, start, stop, **opts)

# Put each parameter into a DataFrame
df_Time   = pandas.DataFrame(hapitime2datetime(data['Timestamp']))
df_scalar = pandas.DataFrame(data['F'])  # magnetic field magnitude
df_vector = pandas.DataFrame(data['B_NEC'])  # magnetic field vector

# Place parameter DataFrames into a single DataFrame
df = pandas.concat([df_Time, df_scalar, df_vector], axis=1)

# Name the columns
# (more generally, one would want to obtain the column labels from information in the meta dict)
df.columns = ['Time', 'F', 'B_N', 'B_E', 'B_C']

# Set Time to be the index
df.set_index('Time', inplace=True)

df

# Add code here

print(df.agg(['mean', 'std']).T)
print("max for 'scalar' column: ", df['F'].max())
print("Time of max scalar: ", df['F'].idxmax())


