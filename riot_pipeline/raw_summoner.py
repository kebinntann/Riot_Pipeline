import os
import time
import requests
import pandas as pd
import snowflake.connector

from dotenv import load_dotenv
from snowflake.connector.pandas_tools import write_pandas

start = time.perf_counter()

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
## Read challenger PUUIDs from Snowflake
# --------------------------------------------------

challenger_df = pd.read_sql(
    """
    SELECT DISTINCT PUUID
    FROM RAW_CHALLENGERS
    """,
    conn
)

# --------------------------------------------------
# Read existing summoners
# First run: RAW_SUMMONER won't exist yet
# --------------------------------------------------

try:

    existing_df = pd.read_sql(
        """
        SELECT DISTINCT PUUID
        FROM RAW_SUMMONER
        """,
        conn
    )

except Exception:

    print("RAW_SUMMONER not found. Loading all PUUIDs.")

    existing_df = pd.DataFrame(
        columns=["PUUID"]
    )

# --------------------------------------------------
# Incremental logic
# --------------------------------------------------

missing_df = challenger_df[
    ~challenger_df["PUUID"].isin(
        existing_df["PUUID"]
    )
]

print(
    f"Found {len(missing_df)} new PUUIDs "
    f"out of {len(challenger_df)} challengers."
)

# --------------------------------------------------
# Riot Account API
# --------------------------------------------------

def get_account(puuid):

    url = (
        f"https://asia.api.riotgames.com/"
        f"riot/account/v1/accounts/by-puuid/{puuid}"
    )

    max_retries = 5

    for attempt in range(max_retries):

        response = requests.get(
            url,
            headers={
                "X-Riot-Token": RIOT_API_KEY
            }
        )

        if response.status_code == 200:

            data = response.json()

            return {
                "PUUID": puuid,
                "GAME_NAME": data["gameName"],
                "TAG_LINE": data["tagLine"]
            }

        elif response.status_code == 429:

            retry_after = int(
                response.headers.get(
                    "Retry-After",
                    5
                )
            )

            print(
                f"429 hit for {puuid[:10]}..., "
                f"waiting {retry_after}s"
            )

            time.sleep(retry_after)

        else:

            print(
                f"Failed {puuid[:10]}..., "
                f"status={response.status_code}"
            )

            return None

    return None

# --------------------------------------------------
# Pull only missing summoners
# --------------------------------------------------

summoner_rows = []

for puuid in missing_df["PUUID"]:

    account = get_account(puuid)

    if account is not None:

        summoner_rows.append(account)

# --------------------------------------------------
# Build dataframe
# --------------------------------------------------

if len(summoner_rows) == 0:

    print("No new summoners found.")

else:

    df_summoner = pd.DataFrame(
        summoner_rows
    )

    print(
        f"Loaded {len(df_summoner)} summoners."
    )

    write_pandas(
        conn,
        df_summoner,
        "RAW_SUMMONER",
        quote_identifiers=False
    )

conn.close()

runtime = time.perf_counter() - start

print(
    f"Pipeline completed in "
    f"{runtime:.2f} seconds"
)