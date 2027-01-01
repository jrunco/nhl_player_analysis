"""
Display an NHL skater's regular-season home vs. road stat splits.

Fetches a player's game log through ``nhlpy.nhl_client.NHLClient`` for a given
season, splits entries by ``homeRoadFlag`` (``"H"`` for home and ``"R"`` for
road), and prints a ``PrettyTable`` comparing overall, home, and road totals,
per-game rates, and per-60-minute rates.

Ways to run script:
    Command-line usage:
        python skater_stats_home_away_split.py <player_id> <season_id>

    Use bash script submit_scripts/run_skater_stats_home_away_split.sh
        ./run_skater_stats_home_away_split.sh (modify input variables)
"""

import numpy as np
import pandas as pd
import sys
from prettytable import PrettyTable, TableStyle

from nhlpy.nhl_client import NHLClient

try:
    from .helper_scripts import toi_string_to_float
except ImportError:
    from helper_scripts import toi_string_to_float


def skater_stats_home_away_split(player_id, season_id):

    """
    Print a home vs. road regular-season stat split table for one skater.

    Calculates overall, home (`homeRoadFlag == "H"`), and away
    (`homeRoadFlag == "R"`) game counts, average time on ice (minutes), average
    shifts, shooting percentage, and totals, per-game averages, and per-60
    rates for points, goals, assists, power-play points/goals/assists, and
    shots (rounded to two decimal places). Also derives `powerPlayAssists`,
    `shorthandedAssists`, and plus/minus rates on the DataFrame before printing
    the formatted `PrettyTable`.

    Args:
        player_id (int | str): NHL player ID passed to
            `NHLClient.stats.player_game_log` (converted to `str`).
        season_id (str): Regular-season identifier in `YYYYYYYY` format
            (for example, `"20262027"`).

    Returns:
        None: Prints the `"Home vs. Road Stat Split"` table to stdout.
    """

    client = NHLClient(debug=False)

    season = season_id

    player_id = str(player_id)
    player_game_stats = client.stats.player_game_log(player_id=str(player_id), season_id=season, game_type="2")

    df_player_game_stats = pd.DataFrame(data=player_game_stats)
    df_player_game_stats["powerPlayAssists"] = df_player_game_stats["powerPlayPoints"] - df_player_game_stats["powerPlayGoals"]
    df_player_game_stats["shorthandedAssists"] = df_player_game_stats["shorthandedPoints"] - df_player_game_stats["shorthandedGoals"]

    df_player_game_stats = toi_string_to_float(df_player_game_stats, "toi", "toi_float")

    df_player_game_stats_home = df_player_game_stats[df_player_game_stats["homeRoadFlag"] == "H"]
    df_player_game_stats_road = df_player_game_stats[df_player_game_stats["homeRoadFlag"] == "R"]

    df_player_game_stats_points_per_game = round(sum(df_player_game_stats["points"])/len(df_player_game_stats), 2)
    df_player_game_stats_points_per_60min = round((sum(df_player_game_stats["points"])/len(df_player_game_stats))/np.mean(df_player_game_stats["toi_float"]) * 60., 2)
    df_player_game_stats_goals_per_game = round(sum(df_player_game_stats["goals"])/len(df_player_game_stats), 2)
    df_player_game_stats_goals_per_60min = round((sum(df_player_game_stats["goals"])/len(df_player_game_stats))/np.mean(df_player_game_stats["toi_float"]) * 60., 2)
    df_player_game_stats_assists_per_game = round(sum(df_player_game_stats["assists"])/len(df_player_game_stats), 2)
    df_player_game_stats_assists_per_60min = round((sum(df_player_game_stats["assists"])/len(df_player_game_stats))/np.mean(df_player_game_stats["toi_float"]) * 60., 2)
    df_player_game_stats_shots_per_game = round(sum(df_player_game_stats["shots"])/len(df_player_game_stats), 2)
    df_player_game_stats_shots_per_60min = round((sum(df_player_game_stats["shots"])/len(df_player_game_stats))/np.mean(df_player_game_stats["toi_float"]) * 60., 2)
    df_player_game_stats_pm_per_game = round(sum(df_player_game_stats["plusMinus"])/len(df_player_game_stats), 2)
    df_player_game_stats_pm_per_60min = round((sum(df_player_game_stats["plusMinus"])/len(df_player_game_stats))/np.mean(df_player_game_stats["toi_float"]) * 60., 2)
    df_player_game_stats_pp_points_per_game = round(sum(df_player_game_stats["powerPlayPoints"])/len(df_player_game_stats), 2)
    df_player_game_stats_pp_points_per_60min = round((sum(df_player_game_stats["powerPlayPoints"])/len(df_player_game_stats))/np.mean(df_player_game_stats["toi_float"]) * 60., 2)
    df_player_game_stats_pp_goals_per_game = round(sum(df_player_game_stats["powerPlayGoals"])/len(df_player_game_stats), 2)
    df_player_game_stats_pp_goals_per_60min = round((sum(df_player_game_stats["powerPlayGoals"])/len(df_player_game_stats))/np.mean(df_player_game_stats["toi_float"]) * 60., 2)
    df_player_game_stats_pp_assists_per_game = round(sum(df_player_game_stats["powerPlayAssists"])/len(df_player_game_stats), 2)
    df_player_game_stats_pp_assists_per_60min = round((sum(df_player_game_stats["powerPlayAssists"])/len(df_player_game_stats))/np.mean(df_player_game_stats["toi_float"]) * 60., 2)
    df_player_game_stats_shooting_percentage = round(sum(df_player_game_stats["goals"])/sum(df_player_game_stats["shots"])*100., 2)

    # make home game stat per game and per 60
    df_player_game_stats_home_points_per_game = round(sum(df_player_game_stats_home["points"])/len(df_player_game_stats_home), 2)
    df_player_game_stats_home_points_per_60min = round((sum(df_player_game_stats_home["points"])/len(df_player_game_stats_home))/np.mean(df_player_game_stats_home["toi_float"]) * 60., 2)
    df_player_game_stats_home_goals_per_game = round(sum(df_player_game_stats_home["goals"])/len(df_player_game_stats_home), 2)
    df_player_game_stats_home_goals_per_60min = round((sum(df_player_game_stats_home["goals"])/len(df_player_game_stats_home))/np.mean(df_player_game_stats_home["toi_float"]) * 60., 2)
    df_player_game_stats_home_assists_per_game = round(sum(df_player_game_stats_home["assists"])/len(df_player_game_stats_home), 2)
    df_player_game_stats_home_assists_per_60min = round((sum(df_player_game_stats_home["assists"])/len(df_player_game_stats_home))/np.mean(df_player_game_stats_home["toi_float"]) * 60., 2)
    df_player_game_stats_home_shots_per_game = round(sum(df_player_game_stats_home["shots"])/len(df_player_game_stats_home), 2)
    df_player_game_stats_home_shots_per_60min = round((sum(df_player_game_stats_home["shots"])/len(df_player_game_stats_home))/np.mean(df_player_game_stats_home["toi_float"]) * 60., 2)
    df_player_game_stats_home_pm_per_game = round(sum(df_player_game_stats_home["plusMinus"])/len(df_player_game_stats_home), 2)
    df_player_game_stats_home_pm_per_60min = round((sum(df_player_game_stats_home["plusMinus"])/len(df_player_game_stats_home))/np.mean(df_player_game_stats_home["toi_float"]) * 60., 2)
    df_player_game_stats_home_pp_points_per_game = round(sum(df_player_game_stats_home["powerPlayPoints"])/len(df_player_game_stats_home), 2)
    df_player_game_stats_home_pp_points_per_60min = round((sum(df_player_game_stats_home["powerPlayPoints"])/len(df_player_game_stats_home))/np.mean(df_player_game_stats_home["toi_float"]) * 60., 2)
    df_player_game_stats_home_pp_goals_per_game = round(sum(df_player_game_stats_home["powerPlayGoals"])/len(df_player_game_stats_home), 2)
    df_player_game_stats_home_pp_goals_per_60min = round((sum(df_player_game_stats_home["powerPlayGoals"])/len(df_player_game_stats_home))/np.mean(df_player_game_stats_home["toi_float"]) * 60., 2)
    df_player_game_stats_home_pp_assists_per_game = round(sum(df_player_game_stats_home["powerPlayAssists"])/len(df_player_game_stats_home), 2)
    df_player_game_stats_home_pp_assists_per_60min = round((sum(df_player_game_stats_home["powerPlayAssists"])/len(df_player_game_stats_home))/np.mean(df_player_game_stats_home["toi_float"]) * 60., 2)
    df_player_game_stats_home_shooting_percentage = round(sum(df_player_game_stats_home["goals"])/sum(df_player_game_stats_home["shots"])*100., 2)

    # make road game stat per game and per 60
    df_player_game_stats_road_points_per_game = round(sum(df_player_game_stats_road["points"])/len(df_player_game_stats_road), 2)
    df_player_game_stats_road_points_per_60min = round((sum(df_player_game_stats_road["points"])/len(df_player_game_stats_road))/np.mean(df_player_game_stats_road["toi_float"]) * 60., 2)
    df_player_game_stats_road_goals_per_game = round(sum(df_player_game_stats_road["goals"])/len(df_player_game_stats_road), 2)
    df_player_game_stats_road_goals_per_60min = round((sum(df_player_game_stats_road["goals"])/len(df_player_game_stats_road))/np.mean(df_player_game_stats_road["toi_float"]) * 60., 2)
    df_player_game_stats_road_assists_per_game = round(sum(df_player_game_stats_road["assists"])/len(df_player_game_stats_road), 2)
    df_player_game_stats_road_assists_per_60min = round((sum(df_player_game_stats_road["assists"])/len(df_player_game_stats_road))/np.mean(df_player_game_stats_road["toi_float"]) * 60., 2)
    df_player_game_stats_road_shots_per_game = round(sum(df_player_game_stats_road["shots"])/len(df_player_game_stats_road), 2)
    df_player_game_stats_road_shots_per_60min = round((sum(df_player_game_stats_road["shots"])/len(df_player_game_stats_road))/np.mean(df_player_game_stats_road["toi_float"]) * 60., 2)
    df_player_game_stats_road_pm_per_game = round(sum(df_player_game_stats_road["plusMinus"])/len(df_player_game_stats_road), 2)
    df_player_game_stats_road_pm_per_60min = round((sum(df_player_game_stats_road["plusMinus"])/len(df_player_game_stats_road))/np.mean(df_player_game_stats_road["toi_float"]) * 60., 2)
    df_player_game_stats_road_pp_points_per_game = round(sum(df_player_game_stats_road["powerPlayPoints"])/len(df_player_game_stats_road), 2)
    df_player_game_stats_road_pp_points_per_60min = round((sum(df_player_game_stats_road["powerPlayPoints"])/len(df_player_game_stats_road))/np.mean(df_player_game_stats_road["toi_float"]) * 60., 2)
    df_player_game_stats_road_pp_goals_per_game = round(sum(df_player_game_stats_road["powerPlayGoals"])/len(df_player_game_stats_road), 2)
    df_player_game_stats_road_pp_goals_per_60min = round((sum(df_player_game_stats_road["powerPlayGoals"])/len(df_player_game_stats_road))/np.mean(df_player_game_stats_road["toi_float"]) * 60., 2)
    df_player_game_stats_road_pp_assists_per_game = round(sum(df_player_game_stats_road["powerPlayAssists"])/len(df_player_game_stats_road), 2)
    df_player_game_stats_road_pp_assists_per_60min = round((sum(df_player_game_stats_road["powerPlayAssists"])/len(df_player_game_stats_road))/np.mean(df_player_game_stats_road["toi_float"]) * 60., 2)
    df_player_game_stats_road_shooting_percentage = round(sum(df_player_game_stats_road["goals"])/sum(df_player_game_stats_road["shots"])*100., 2)


    table = PrettyTable(['Stat', 'All Games', "Home Games", "Away Games"])
    table.title = "Home vs. Road Stat Split"
    table.add_row(['# of games', len(df_player_game_stats), len(df_player_game_stats_home), len(df_player_game_stats_road)])
    table.add_row(['Average TOI [minutes]', round(np.mean(df_player_game_stats["toi_float"]), 2), round(np.mean(df_player_game_stats_home["toi_float"]), 2), round(np.mean(df_player_game_stats_road["toi_float"]), 2)])
    table.add_row(['Average # of Shifts', round(np.mean(df_player_game_stats["shifts"]), 2), round(np.mean(df_player_game_stats_home["shifts"]), 2), round(np.mean(df_player_game_stats_road["shifts"]), 2)])
    table.add_divider()
    table.add_row(['Total Points', sum(df_player_game_stats["points"]), sum(df_player_game_stats_home["points"]), sum(df_player_game_stats_road["points"])])
    table.add_row(['Total Points per Game', df_player_game_stats_points_per_game, df_player_game_stats_home_points_per_game, df_player_game_stats_road_points_per_game])
    table.add_row(['Total Points per 60 minutes', df_player_game_stats_points_per_60min, df_player_game_stats_home_points_per_60min, df_player_game_stats_road_points_per_60min])
    table.add_divider()
    table.add_row(['Total Goals', sum(df_player_game_stats["goals"]), sum(df_player_game_stats_home["goals"]), sum(df_player_game_stats_road["goals"])])
    table.add_row(['Total Goals per Game', df_player_game_stats_goals_per_game, df_player_game_stats_home_goals_per_game, df_player_game_stats_road_goals_per_game])
    table.add_row(['Total Goals per 60 minutes', df_player_game_stats_goals_per_60min, df_player_game_stats_home_goals_per_60min, df_player_game_stats_road_goals_per_60min])
    table.add_divider()
    table.add_row(['Total Assists', sum(df_player_game_stats["assists"]), sum(df_player_game_stats_home["assists"]), sum(df_player_game_stats_road["assists"])])
    table.add_row(['Total Assists per Game', df_player_game_stats_assists_per_game, df_player_game_stats_home_assists_per_game, df_player_game_stats_road_assists_per_game])
    table.add_row(['Total Assists per 60 minutes', df_player_game_stats_assists_per_60min, df_player_game_stats_home_assists_per_60min, df_player_game_stats_road_assists_per_60min])
    table.add_divider()
    table.add_row(['Total PP Points', sum(df_player_game_stats["powerPlayPoints"]), sum(df_player_game_stats_home["powerPlayPoints"]), sum(df_player_game_stats_road["powerPlayPoints"])])
    table.add_row(['Total PP Points per Game', df_player_game_stats_pp_points_per_game, df_player_game_stats_home_pp_points_per_game, df_player_game_stats_road_pp_points_per_game])
    table.add_row(['Total PP Points per 60 minutes', df_player_game_stats_pp_points_per_60min, df_player_game_stats_home_pp_points_per_60min, df_player_game_stats_road_pp_points_per_60min])
    table.add_divider()
    table.add_row(['Total PP Goals', sum(df_player_game_stats["powerPlayGoals"]), sum(df_player_game_stats_home["powerPlayGoals"]), sum(df_player_game_stats_road["powerPlayGoals"])])
    table.add_row(['Total PP Goals per Game', df_player_game_stats_pp_goals_per_game, df_player_game_stats_home_pp_goals_per_game, df_player_game_stats_road_pp_goals_per_game])
    table.add_row(['Total PP Goals per 60 minutes', df_player_game_stats_pp_goals_per_60min, df_player_game_stats_home_pp_goals_per_60min, df_player_game_stats_road_pp_goals_per_60min])
    table.add_divider()
    table.add_row(['Total PP Assists', sum(df_player_game_stats["powerPlayAssists"]), sum(df_player_game_stats_home["powerPlayAssists"]), sum(df_player_game_stats_road["powerPlayAssists"])])
    table.add_row(['Total PP Assists per Game', df_player_game_stats_pp_assists_per_game, df_player_game_stats_home_pp_assists_per_game, df_player_game_stats_road_pp_assists_per_game])
    table.add_row(['Total PP Assists per 60 minutes', df_player_game_stats_pp_assists_per_60min, df_player_game_stats_home_pp_assists_per_60min, df_player_game_stats_road_pp_assists_per_60min])
    table.add_divider()
    table.add_row(['Total Shots', sum(df_player_game_stats["shots"]), sum(df_player_game_stats_home["shots"]), sum(df_player_game_stats_road["shots"])])
    table.add_row(['Total Shots per Game', df_player_game_stats_shots_per_game, df_player_game_stats_home_shots_per_game, df_player_game_stats_road_shots_per_game])
    table.add_row(['Total Shots per 60 minutes', df_player_game_stats_shots_per_60min, df_player_game_stats_home_shots_per_60min, df_player_game_stats_road_shots_per_60min])
    table.add_row(['Total Shooting %', df_player_game_stats_shooting_percentage, df_player_game_stats_home_shooting_percentage, df_player_game_stats_road_shooting_percentage])
    #table.set_style(DOUBLE_BORDER)
    print(table)


if __name__ == "__main__":

    skater_stats_home_away_split(sys.argv[1], sys.argv[2])
