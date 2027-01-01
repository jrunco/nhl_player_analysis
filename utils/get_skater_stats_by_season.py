"""
Build a season-by-season regular-season NHL skater stats DataFrame.

Fetches a player's career season totals through
``nhlpy.nhl_client.NHLClient``, filters to NHL regular-season rows
(``leagueAbbrev == "NHL"`` and ``gameTypeId == 2``), computes special-teams,
even-strength, and per-game columns, converts ``avgToi`` to float minutes, and
maps each team name to a local PNG logo path.

Ways to run script:
    Command-line usage:
        python get_skater_stats_by_season.py <player_id> <path_to_team_images>

    Use bash script submit_scripts/run_get_skater_stats_by_season.sh
        ./run_get_skater_stats_by_season.sh (modify input variables)
"""

import numpy as np
import pandas as pd
import sys

from nhlpy.nhl_client import NHLClient

try:
    from .query_skater_stats import query_skater_stats
except ImportError:
    from query_skater_stats import query_skater_stats

def get_skater_stats_by_season(player_id, path_to_team_images):

    """
    Fetch and enrich NHL regular-season career stats by season for one skater.

    Calls ``NHLClient(debug=False).stats.player_career_stats(player_id=player_id)``,
    keeps rows where ``leagueAbbrev == "NHL"`` and ``gameTypeId == 2``, and
    resets the index. Derives:

    - Special-teams assists: ``powerPlayAssists`` and ``shorthandedAssists``.
    - Even-strength totals: ``even_strength_goals``, ``even_strength_assists``,
      and ``even_strength_points``.
    - Per-game rates: ``assists_per_game``, ``goals_per_game``,
      ``points_per_game``, ``powerPlayGoals_per_game``,
      ``powerPlayAssists_per_game``, ``powerPlayPoints_per_game``,
      ``shorthandedGoals_per_game``, ``shorthandedAssists_per_game``,
      ``shorthandedPoints_per_game``, ``even_strength_goals_per_game``,
      ``even_strength_assists_per_game``, ``even_strength_points_per_game``,
      and ``shots_per_game``.
    - Plotting and display fields: ``season_label`` (first 4 characters of
      ``season`` as string), ``season_plot`` (same 4-digit year as ``int``),
      ``team_names`` (extracted from ``teamName["default"]``), ``avgToi_float``
      (``"MM:SS"`` converted to decimal minutes), and ``team_img`` (mapped from
      the 32 current NHL team names to ``<path_to_team_images><team>.png``).

    Drops the nested ``teamName``, ``teamCommonName``, and
    ``teamPlaceNameWithPreposition`` columns.

    Args:
        player_id (int | str): NHL player identifier passed to
            ``client.stats.player_career_stats`` (e.g., ``"8478402"``).
        path_to_team_images (str): Directory prefix prepended directly to each
            lowercase snake-case team PNG filename (include a trailing path
            separator such as ``"/"``).

    Returns:
        pandas.DataFrame: Filtered and enriched regular-season stats with one
            row per NHL season stint.
    """

    path_to_images = path_to_team_images

    images = {
        "Anaheim Ducks": path_to_images+"anaheim_ducks.png",
        "Boston Bruins": path_to_images+"boston_bruins.png",
        "Buffalo Sabres": path_to_images+"buffalo_sabres.png",
        "Calgary Flames": path_to_images+"calgary_flames.png",
        "Carolina Hurricanes": path_to_images+"carolina_hurricanes.png",
        "Chicago Blackhawks": path_to_images+"chicago_blackhawks.png",
        "Colorado Avalanche": path_to_images+"colorado_avalanche.png",
        "Columbus Blue Jackets": path_to_images+"columbus_blue_jackets.png",
        "Dallas Stars": path_to_images+"dallas_stars.png",
        "Detroit Red Wings": path_to_images+"detroit_red_wings.png",
        "Edmonton Oilers": path_to_images+"edmonton_oilers.png",
        "Florida Panthers": path_to_images+"florida_panthers.png",
        "Los Angeles Kings": path_to_images+"los_angeles_kings.png",
        "Minnesota Wild": path_to_images+"minnesota_wild.png",
        "Montréal Canadiens": path_to_images+"montreal_canadiens.png",
        "Nashville Predators": path_to_images+"nashville_predators.png",
        "New Jersey Devils": path_to_images+"new_jersey_devils.png",
        "New York Islanders": path_to_images+"new_york_islanders.png",
        "New York Rangers": path_to_images+"new_york_rangers.png",
        "Ottawa Senators": path_to_images+"ottawa_senators.png",
        "Philadelphia Flyers": path_to_images+"philadelphia_flyers.png",
        "Pittsburgh Penguins": path_to_images+"pittsburgh_penguins.png",
        "San Jose Sharks": path_to_images+"san_jose_sharks.png",
        "Seattle Kraken": path_to_images+"seattle_kraken.png",
        "St. Louis Blues": path_to_images+"st_louis_blues.png",
        "Tampa Bay Lightning": path_to_images+"tampa_bay_lightning.png",
        "Toronto Maple Leafs": path_to_images+"toronto_maple_leafs.png",
        "Utah Mammoth": path_to_images+"utah_mammoth.png",
        "Vancouver Canucks": path_to_images+"vancouver_canucks.png",
        "Vegas Golden Knights": path_to_images+"vegas_golden_knights.png",
        "Washington Capitals": path_to_images+"washington_capitals.png",
        "Winnipeg Jets": path_to_images+"winnipeg_jets.png"
    }

    client = NHLClient(debug=False)

    # define player
    career_stats = client.stats.player_career_stats(player_id=player_id)  # "8478402" = Connor McDavid

    # set up dataframe
    df_nhl_rs_career_stats = pd.DataFrame(career_stats["seasonTotals"])
    df_nhl_rs_career_stats = df_nhl_rs_career_stats[df_nhl_rs_career_stats["leagueAbbrev"] == "NHL"]
    df_nhl_rs_career_stats = df_nhl_rs_career_stats[df_nhl_rs_career_stats["gameTypeId"] == 2]
    df_nhl_rs_career_stats = df_nhl_rs_career_stats.reset_index(drop=True)

    # calculate pp_asists and sh_assists and add them to the stats/game below
    df_nhl_rs_career_stats["powerPlayAssists"] = df_nhl_rs_career_stats["powerPlayPoints"] - df_nhl_rs_career_stats["powerPlayGoals"]
    df_nhl_rs_career_stats["shorthandedAssists"] = df_nhl_rs_career_stats["shorthandedPoints"] - df_nhl_rs_career_stats["shorthandedGoals"]

    # calculate even strength stats
    df_nhl_rs_career_stats["even_strength_goals"] = df_nhl_rs_career_stats["goals"] - (df_nhl_rs_career_stats["powerPlayGoals"] + df_nhl_rs_career_stats["shorthandedGoals"])
    df_nhl_rs_career_stats["even_strength_assists"] = df_nhl_rs_career_stats["assists"] - (df_nhl_rs_career_stats["powerPlayAssists"] + df_nhl_rs_career_stats["shorthandedAssists"])
    df_nhl_rs_career_stats["even_strength_points"] = df_nhl_rs_career_stats["points"] - (df_nhl_rs_career_stats["powerPlayPoints"] + df_nhl_rs_career_stats["shorthandedPoints"])

    ## get stats/game
    df_nhl_rs_career_stats["assists_per_game"] = df_nhl_rs_career_stats["assists"]/df_nhl_rs_career_stats["gamesPlayed"]
    df_nhl_rs_career_stats["goals_per_game"] = df_nhl_rs_career_stats["goals"]/df_nhl_rs_career_stats["gamesPlayed"]
    df_nhl_rs_career_stats["points_per_game"] = df_nhl_rs_career_stats["points"]/df_nhl_rs_career_stats["gamesPlayed"]
    df_nhl_rs_career_stats["powerPlayGoals_per_game"] = df_nhl_rs_career_stats["powerPlayGoals"]/df_nhl_rs_career_stats["gamesPlayed"]
    df_nhl_rs_career_stats["powerPlayAssists_per_game"] = df_nhl_rs_career_stats["powerPlayAssists"]/df_nhl_rs_career_stats["gamesPlayed"]
    df_nhl_rs_career_stats["powerPlayPoints_per_game"] = df_nhl_rs_career_stats["powerPlayPoints"]/df_nhl_rs_career_stats["gamesPlayed"]
    df_nhl_rs_career_stats["shorthandedGoals_per_game"] = df_nhl_rs_career_stats["shorthandedGoals"]/df_nhl_rs_career_stats["gamesPlayed"]
    df_nhl_rs_career_stats["shorthandedAssists_per_game"] = df_nhl_rs_career_stats["shorthandedAssists"]/df_nhl_rs_career_stats["gamesPlayed"]
    df_nhl_rs_career_stats["shorthandedPoints_per_game"] = df_nhl_rs_career_stats["shorthandedPoints"]/df_nhl_rs_career_stats["gamesPlayed"]
    df_nhl_rs_career_stats["even_strength_goals_per_game"] = df_nhl_rs_career_stats["even_strength_goals"]/df_nhl_rs_career_stats["gamesPlayed"]
    df_nhl_rs_career_stats["even_strength_assists_per_game"] = df_nhl_rs_career_stats["even_strength_assists"]/df_nhl_rs_career_stats["gamesPlayed"]
    df_nhl_rs_career_stats["even_strength_points_per_game"] = df_nhl_rs_career_stats["even_strength_points"]/df_nhl_rs_career_stats["gamesPlayed"]
    df_nhl_rs_career_stats["shots_per_game"] = df_nhl_rs_career_stats["shots"]/df_nhl_rs_career_stats["gamesPlayed"]

    # define season start
    df_nhl_rs_career_stats["season_label"] = df_nhl_rs_career_stats['season']
    df_nhl_rs_career_stats['season_label'] = df_nhl_rs_career_stats['season_label'].astype('string')
    df_nhl_rs_career_stats["season_label"] = df_nhl_rs_career_stats['season_label'].str[:4]

    # get team name
    teams = pd.DataFrame(df_nhl_rs_career_stats["teamName"]) # df_nhl_rs_career_stats['teamCommonName'] gives just the team name (e.g., sharks)
    # might have to do for loop...
    team_names = []
    for i in range(len(teams)):
        team_names.append(teams["teamName"][i]["default"])
    team_names = np.array(team_names)
    df_nhl_rs_career_stats["team_names"] = team_names

    df_nhl_rs_career_stats = df_nhl_rs_career_stats.drop(columns=['teamName', 'teamCommonName', 'teamPlaceNameWithPreposition'])

    # convert avgToi from a string to a float
    minutes = np.zeros(len(df_nhl_rs_career_stats))
    seconds = np.zeros(len(df_nhl_rs_career_stats))
    for i in range(len(df_nhl_rs_career_stats)):
        minutes[i], seconds[i] = map(int, df_nhl_rs_career_stats["avgToi"].values[i].split(":"))
    df_nhl_rs_career_stats["avgToi_float"] = minutes + (seconds / 60.)

    # set up data to plot images
    df_nhl_rs_career_stats["team_img"] = df_nhl_rs_career_stats["team_names"].map(images)
    df_nhl_rs_career_stats["season_plot"] = df_nhl_rs_career_stats["season"].astype(str).str[:4].astype(int)

    return df_nhl_rs_career_stats


if __name__ == "__main__":

    df_skater_stats_each_season = get_skater_stats_by_season(sys.argv[1], sys.argv[2])
    print(df_skater_stats_each_season)
