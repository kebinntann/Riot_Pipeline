import os
import time
import requests
import pandas as pd
import snowflake.connector

from dotenv import load_dotenv
from snowflake.connector.pandas_tools import write_pandas

load_dotenv()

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
    return res.json()

def connect(data, name):
    write_pandas(
    conn,
    data,
    name,
    quote_identifiers=False
    )


#Lemondog

url = "https://sg2.api.riotgames.com/lol/league/v4/entries/by-puuid/-qHYoT23qMM5oOfhrv89216ZL44_UTPDkeythoR9dECc3dkMAbIoA9c_tITHcGaLRkBcdA0Z7b9G5g"

data = ingest(url)

data = pd.DataFrame(data)

print(data.info())

#connect(data.drop(columns=['puuid']), 'RAW_LEMON')

#Matchid

url = "https://sea.api.riotgames.com/lol/match/v5/matches/by-puuid/-qHYoT23qMM5oOfhrv89216ZL44_UTPDkeythoR9dECc3dkMAbIoA9c_tITHcGaLRkBcdA0Z7b9G5g/ids?count=10"

data = ingest(url)

data = pd.DataFrame(data)

data = data.rename(columns={
    0: "match_id"
})

print(data)

#connect(data, 'RAW_MATCH_ID')

#Live Game

url = "https://sg2.api.riotgames.com/lol/spectator/v5/active-games/by-summoner/-qHYoT23qMM5oOfhrv89216ZL44_UTPDkeythoR9dECc3dkMAbIoA9c_tITHcGaLRkBcdA0Z7b9G5g"

data = ingest(url)

#data = pd.DataFrame(data)
#for x in data['participants']:
 #   print(data['participants'][x]['puuid'])

participants = data['participants']

for x in participants:
    print(pd.DataFrame([x])['puuid'])