
import numpy as np
import pandas as pd

from pathlib import Path
import sys

import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
from matplotlib import rc
plt.rcParams.update({'font.size':22})

from tabulate import tabulate
from prettytable import PrettyTable, TableStyle
from IPython.display import display, HTML
from datetime import date, datetime, timedelta

from nhlpy.nhl_client import NHLClient

from nhlpy.api.query.builder import QueryBuilder, QueryContext
from nhlpy.api.query.filters.draft import DraftQuery
from nhlpy.api.query.filters.season import SeasonQuery
from nhlpy.api.query.filters.game_type import GameTypeQuery
from nhlpy.api.query.filters.position import PositionQuery, PositionTypes
from nhlpy.api.query.filters.franchise import FranchiseQuery
from nhlpy.api.query.filters.shoot_catch import ShootCatchesQuery
from nhlpy.api.query.filters.status import StatusQuery
from nhlpy.api.query.filters.opponent import OpponentQuery
from nhlpy.api.query.filters.home_road import HomeRoadQuery
from nhlpy.api.query.filters.experience import ExperienceQuery
from nhlpy.api.query.filters.decision import DecisionQuery


fp_games_started = 0.0
fp_wins = 5.0
fp_losses = 0.0
fp_goals_against = -3.0
fp_shots_against = 0.0
fp_saves = 0.5
fp_shutouts = 5.0


client = NHLClient()

''' multiple options for stats_type:
stats_type (str): Type of statistics to retrieve:
            'summary', 'advanced', 'bios', 'daysrest', 'penaltyShots',
            'savesByStrength', 'shootout', 'startedVsRelieved'


"daysrest" gives the following information --> useful for save % based on # of days rest
[{'gamesPlayed': 58,
  'gamesPlayedDaysRest0': 0,
  'gamesPlayedDaysRest1': 27,
  'gamesPlayedDaysRest2': 20,
  'gamesPlayedDaysRest3': 5,
  'gamesPlayedDaysRest4Plus': 6,
  'gamesStarted': 58,
  'goalieFullName': 'Andrei Vasilevskiy',
  'lastName': 'Vasilevskiy',
  'losses': 15,
  'otLosses': 4,
  'playerId': 8476883,
  'savePct': 0.91233,
  'savePctDaysRest0': None,
  'savePctDaysRest1': 0.92039,
  'savePctDaysRest2': 0.90835,
  'savePctDaysRest3': 0.88571,
  'savePctDaysRest4Plus': 0.90643,
  'seasonId': 20252026,
  'shootsCatches': 'L',
  'teamAbbrevs': 'TBL',
  'ties': None,
  'wins': 39},
'''

# Get basic goalie stats
# not defining the stats_type defaults to the summary
basic_goalie_stats = client.stats.goalie_stats_summary(
    start_season="20252026",
    end_season="20252026",
    limit=100#-1
)
df_basic_goalie_stats = pd.DataFrame(basic_goalie_stats)
df_basic_goalie_stats_sorted = df_basic_goalie_stats.sort_values(by='playerId')


# Get advanced goalie stats
adv_goalie_stats = client.stats.goalie_stats_summary(
    start_season="20252026",
    end_season="20252026",
    stats_type="advanced",
    limit=100#-1
)
df_adv_goalie_stats = pd.DataFrame(adv_goalie_stats)
df_adv_goalie_stats_sorted = df_adv_goalie_stats.sort_values(by='playerId')


#df_all_goalie_stats = pd.merge(df_basic_goalie_stats, df_adv_goalie_stats, on="playerId", how='inner')
df_all_goalie_stats = pd.merge(df_basic_goalie_stats, df_adv_goalie_stats, on="playerId", suffixes=('', '_drop'))
df_all_goalie_stats = df_all_goalie_stats.drop(columns=[col for col in df_all_goalie_stats.columns if col.endswith('_drop')])

'''
# find common columns
common_cols = list(set(df_basic_goalie_stats_sorted.columns) & set(df_adv_goalie_stats_sorted.columns))
df_all_goalie_stats = pd.merge(df_basic_goalie_stats_sorted, df_adv_goalie_stats_sorted, on=common_cols, how='inner')
'''



#### make client.stats.goalie_stats_summary() able to get more than 100 goalies
all_data = []
start = 0
limit = 100

season = "20242025"

''' this actually isn't needed
# first query
response = client.stats.goalie_stats_summary(
    start_season="20202021",#season,
    end_season="20262027",#season,
    limit=limit,
    start=start
)

all_data.extend(response)
'''
while True:
    prev_all_data_length = len(all_data)

    #start += limit
    response = client.stats.goalie_stats_summary(
        start_season="20202021",#season,
        end_season="20262027",#season,
        limit=limit,
        start=start
    )
    all_data.extend(response)

    start += limit
    if len(all_data) == prev_all_data_length:
        break

df_basic_goalie_stats_v2 = pd.DataFrame(all_data)


#### make the above test a function
''' this function is great, keep it '''
def query_goalie_stats(season_start, season_end, stats_type, limit: int = 100):

    all_data = []
    start = 0
    limit = 100

    while True:
        prev_all_data_length = len(all_data)

        response = client.stats.goalie_stats_summary(
            start_season=season_start,
            end_season=season_end,
            stats_type=stats_type,
            limit=limit,
            start=start
        )
        all_data.extend(response)
        start += limit

        if len(all_data) == prev_all_data_length:
            break

    df_all_data = pd.DataFrame(all_data)

    return df_all_data

df_summary_goalie_stats = query_goalie_stats("20262027", "20262027", "summary")
df_summary_goalie_stats = df_summary_goalie_stats.sort_values(by='playerId')

df_advanced_goalie_stats = query_goalie_stats("20262027", "20262027", "advanced")
df_advanced_goalie_stats = df_advanced_goalie_stats.sort_values(by='playerId')

df_daysrest_goalie_stats = query_goalie_stats("20262027", "20262027", "daysrest") # stats broken down by # of days rest
df_daysrest_goalie_stats = df_daysrest_goalie_stats.sort_values(by='playerId')

df_penaltyShots_goalie_stats = query_goalie_stats("20262027", "20262027", "penaltyShots") # penalty shots (shootouts not included)
df_penaltyShots_goalie_stats = df_penaltyShots_goalie_stats.sort_values(by='playerId')

df_savesByStrength_goalie_stats = query_goalie_stats("20262027", "20262027", "savesByStrength") # PP vs SH vs even strength
df_savesByStrength_goalie_stats = df_savesByStrength_goalie_stats.sort_values(by='playerId')

df_shootout_goalie_stats = query_goalie_stats("20262027", "20262027", "shootout") # shootout stats
df_shootout_goalie_stats = df_shootout_goalie_stats.sort_values(by='playerId')

df_startedVsRelieved_goalie_stats = query_goalie_stats("20262027", "20262027", "startedVsRelieved") # stats in starts vs relief appearances
df_startedVsRelieved_goalie_stats = df_startedVsRelieved_goalie_stats.sort_values(by='playerId')

### TODO
### sort above dfs by player ID, then merge the ones I want





# i can get game log for goalies
goalie_game_log = client.stats.player_game_log(
    player_id="8482137", # Yaroslav Askarov
    season_id="20252026",
    game_type=2  # Regular season
)
df_goalie_game_log = pd.DataFrame(goalie_game_log)

team_full_schedule = client.schedule.team_season_schedule(team_abbr="SJS", season="20252026")
#df_team_full_schedule = pd.DataFrame(team_full_schedule) ## does not work


'''
idea hub
- with both basic and advnaced season dfs i can get fantasy points and other useful metrics for 2+ players
    - this is good for 1 goalie analysis and 2+ goalie analysis
- with game log and schedule i can see how patterns on when 1 goalie starts and recent trends
    - this is good for just one goalie analysis
'''













"""
all_data = []
start = 0
limit = 10

while True:
    response = client.stats.goalie_stats_summary(
        start_season="20252026",
        end_season="20252026",
        limit=limit,
        start=start
    )

    total = response['total']
    batch_data = response['data']
    all_data.extend(batch_data)

    if len(all_data) >= total:
        break

    start += limit
"""

















###
