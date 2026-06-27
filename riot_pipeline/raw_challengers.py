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

# Challenger Players

url = "https://sg2.api.riotgames.com/lol/league/v4/challengerleagues/by-queue/RANKED_SOLO_5x5"

data = ingest(url)

entries = data["entries"]

df_players = pd.DataFrame(entries)

print(df_players)

connect(df_players, 'RAW_CHALLENGERS')