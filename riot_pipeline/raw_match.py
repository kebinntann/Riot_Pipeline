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

# --------------------------------------------------
## Match API
# --------------------------------------------------

def get_matchids(puuid):
    url = f"https://sea.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids?count=10"

    response = requests.get(
            url,
            headers={
                "X-Riot-Token": RIOT_API_KEY
            }
        )
    
    data = response.json()

    return pd.DataFrame({
        'match_id': data
    })


print(get_matchids('yQRNMzq7o0iS0tnX0FDgLMgH4ePYIc2_YeXsfwLt_jSOggMLx3OBIcsnH1UYGvBPYr9XTYM5CSPxew'))