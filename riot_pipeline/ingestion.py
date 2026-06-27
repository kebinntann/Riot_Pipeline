import requests
from config import RIOT_API_KEY
import pandas as pd

# Challenger Players

url = "https://sg2.api.riotgames.com/lol/league/v4/challengerleagues/by-queue/RANKED_SOLO_5x5"

headers = {"X-Riot-Token": RIOT_API_KEY}

res = requests.get(url, headers=headers)
data = res.json()

entries = data["entries"]

df_players = pd.DataFrame(entries)

print(df_players)

# puuid

def get_puuid(x: int):
    return df_players['puuid'][x-1]
    
def print_puuid(x: int):
    print(f'Rank {x} player: ' + get_puuid(x))

print_puuid(1)

# match id

def get_matches(puuid):
    url = f"https://sea.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids?count=10"

    res = requests.get(url, headers=headers)
    return res.json()

get_matches(get_puuid(1))

print(get_matches(get_puuid(1)))

# match details

def get_match(match_id):
    url = f"https://sea.api.riotgames.com/lol/match/v5/matches/{match_id}"

    res = requests.get(url, headers=headers)
    return res.json()

match = get_match(get_matches(get_puuid(100))[0])

participants = match["info"]["participants"]

df = pd.DataFrame(participants)

print(df.head())
print(df.describe())
print(df.info())

pd.set_option('display.max_colwidth', None)

print(df[['championName', 'kills', 'deaths', 'assists', 'win', 'totalDamageDealtToChampions', 'riotIdGameName']])
print(match["info"]['gameDuration']/60)
print(df[['puuid']])