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


url = "https://sg2.api.riotgames.com/lol/spectator/v5/active-games/by-summoner/6ojHsyttzES3dL3aeVCiUiMShHs-GM94ZhiMilaMUnNl6RUHvj8TJo1rVzqIm8HrRn1c2ulxP7u2Hg"

data = ingest(url)

print(data)

participants = data['participants']

players = pd.DataFrame(participants)[['puuid']]
print(players)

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


