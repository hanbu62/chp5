#%%
import pandas as pd
import matplotlib.pyplot as plt

def classify_daytype(df):
    """Adds daytype (weekday/weekend) to timeseries column

    Args:
        df (df): timeseries df with 'datetime' column

    Returns:
        df: timeseries df with 'datetime' and 'daytype' columns
    """
    df['weekday'] = df['datetime'].dt.weekday
    df['daytype'] = "weekday"
    df.loc[df['weekday'] >= 5,'daytype'] = "weekend"
    
    return df

def enrich_datetime(df):
    df['hour'] = df['datetime'].dt.hour
    df['month'] = df['datetime'].dt.month
    df['date'] = df['datetime'].dt.date
    
    return df

def normalise_demand(df):
    
    for demand_col in df.columns[1:]:
        df[demand_col] = pd.to_numeric(df[demand_col], errors='coerce')
        max_demand = df[demand_col].max()
        df[demand_col] = df[demand_col]/max_demand
    return df

def group_by_day(df, demand_col):
    group_keys = ['daytype','hour']

    summary = df.groupby(group_keys)[demand_col].mean().reset_index()
    result = summary.pivot(
        index='hour', 
        columns='daytype', 
        values=demand_col
        ).reset_index()
    
    return result

def plot_day_summary(df,plot_name):
    plt.figure()
    plt.plot(
        df['hour'].index,
        df['weekday'],
        label = "weekday")
    plt.plot(
        df['hour'].index,
        df['weekend'],
        label = "weekend")
    plt.title(plot_name)
    plt.legend()
    plt.show()
    
    return 


#%%
data_1 = pd.read_csv('./data.csv') # broadacres data
data_1.columns = ['datetime', 'power']

data_2 = pd.read_csv('./data_2.csv') # vdv data
data_2.columns = ['datetime', 'house','flat', 'estate']

data_3 = pd.read_csv('./L1-train.csv') #GEFCOM14 data
data_3 = data_3.iloc[:,2:4]
data_3.columns = ['datetime', 'demand']

data_4_all = pd.read_csv('./block_0.csv') #London smart meter data
data_4_all.columns = ['meterID','datetime', 'demand']
meter_ids = data_4_all['meterID'].drop_duplicates().reset_index(drop=True)
data_4 = data_4_all.loc[data_4_all['meterID'] == meter_ids[2],:]
data_4 = data_4.iloc[:,1:3]
data_4.columns = ['datetime', 'demand']
# convert kWh/hh to kW
data_4['demand'] = pd.to_numeric(data_4['demand'], errors='coerce')*2
# %%
data_1['datetime'] = pd.to_datetime(data_1['datetime'])
data_2['datetime'] = pd.to_datetime(data_2['datetime'])
data_3['datetime'] = pd.to_datetime(data_3['datetime'])
data_4['datetime'] = pd.to_datetime(data_4['datetime'])

data_3 = data_3.iloc[-8760*2:,:]
data_4 = data_4.iloc[-8760:,:]

data_1 = normalise_demand(data_1)
data_2 = normalise_demand(data_2)
data_3 = normalise_demand(data_3)
# data_4 = normalise_demand(data_4)

data_4.plot(x='datetime',y='demand')


#%%
plt.figure()
plt.plot(data_1['datetime'], data_1['power'])
plt.title("Broadacres")
plt.show()

for col in data_2.columns[1:3]:
    plt.figure()
    plt.plot(data_2['datetime'], data_2[col])
    plt.title(col)
    plt.show

plt.figure()
plt.plot(data_3['datetime'], data_3['demand'])
plt.title("GEFCOM")
plt.show()

plt.figure()
plt.plot(data_4['datetime'], data_4['demand'])
plt.title("London Smart Meter")
plt.show()

#%%
data_1 = classify_daytype(data_1)
data_2 = classify_daytype(data_2)
data_3 = classify_daytype(data_3)
data_4 = classify_daytype(data_4)


data_1 = enrich_datetime(data_1)
data_2 = enrich_datetime(data_2)
data_3 = enrich_datetime(data_3)
data_4 = enrich_datetime(data_4)

# peak_id = data_4.groupby('date')['demand'].idxmax()
# daily_peaks = data_4.loc[peak_id, ['date', 'hour','demand']]
# plt.figure(figsize=(10, 6))
# plt.hist(daily_peaks['hour'], bins=24, edgecolor='black')
# plt.xlabel('Hour of Day')
# plt.ylabel('Frequency')
# plt.title('Distribution of Daily Peak Demand Hours')
# plt.xticks(range(0, 24))
# plt.grid(axis='y', alpha=0.3)
# plt.show()

# %%
day_summary_1 = group_by_day(data_1,'power')
day_summary_2a = group_by_day(data_2,'house')
day_summary_2b = group_by_day(data_2,'flat')
day_summary_3 = group_by_day(data_3,'demand')
day_summary_4 = group_by_day(data_4,'demand')

plot_day_summary(day_summary_1,"Broadacres")
plot_day_summary(day_summary_2a,"House")
plot_day_summary(day_summary_2b,"Flat")
plot_day_summary(day_summary_3,"Gefcom")
plot_day_summary(day_summary_4,"London Smart Meter")

# %%
