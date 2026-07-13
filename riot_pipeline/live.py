import os
import time
import requests
import pandas as pd
import snowflake.connector
import sys

from dotenv import load_dotenv
from snowflake.connector.pandas_tools import write_pandas

load_dotenv()

start = time.perf_counter()

RIOT_API_KEY = os.getenv("RIOT_API_KEY")

conn = snowflake.connector.connect(
    user='kebinn',
    password='As_JGPmY2TQ!h76',
    account='pz30598.ap-southeast-1',
    warehouse='LOL_WH',
    database='LOL_DB',
    schema='BRONZE'
)

def ingest(url):
    headers = {"X-Riot-Token": RIOT_API_KEY}
    res = requests.get(url, headers=headers)

    if res.status_code == 401:
        runtime = time.perf_counter() - start
        print(f'Runtime: {runtime:.2f}')
        sys.exit("Unkown apikey")

    return res.json()

   
    print('No live Game')
    
def connect(data, name):
    write_pandas(
    conn,
    data,
    name,
    quote_identifiers=False
    )


url = "https://sg2.api.riotgames.com/lol/spectator/v5/active-games/by-summoner/-qHYoT23qMM5oOfhrv89216ZL44_UTPDkeythoR9dECc3dkMAbIoA9c_tITHcGaLRkBcdA0Z7b9G5g"

data = ingest(url)

print(data)

participants = data['participants']

players = pd.DataFrame(participants)[['puuid','championId', 'riotId']]
print(players)
connect(players, 'RAW_LIVE')

#-----------------------------------

concat_df = []

for puuid in players["puuid"]:
    url = f"https://sg2.api.riotgames.com/lol/league/v4/entries/by-puuid/{puuid}"

    headers = {"X-Riot-Token": RIOT_API_KEY}
    res = requests.get(url, headers=headers)

    if res.status_code != 200:
        None

    if res.status_code == 200:
        data = res.json()
        df = pd.DataFrame(data)
        df["puuid"] = puuid  # Add the key back in
        print(df)
        concat_df.append(df)


league_df = pd.concat(concat_df, ignore_index=True)

print(league_df)

connect(league_df, 'RAW_LIVE_PLAYERS')



runtime = time.perf_counter() - start
print(f'Runtime: {runtime:.2f}')