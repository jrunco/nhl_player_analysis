"""
Calculate and display an NHL skater's single-season fantasy points.

Queries ``"summary"``, ``"realtime"``, and ``"faceoffwins"`` reports via
``query_skater_stats`` for one season, applies caller-supplied fantasy scoring
weights across 14 stat categories, prints a ``PrettyTable`` breakdown by stat,
and returns the total fantasy points.

Ways to run script:
    Command-line usage:
        python skater_single_season_fantasy_points.py <skater_name> <season> \
            <goals> <assists> <plusminus> <pp_goals> <pp_assists> <sh_goals> \
            <sh_assists> <gwg> <shots> <hits> <blocks> <fowins> <folosses> <pims>

    Use bash script submit_scripts/run_skater_single_season_fantasy_points.sh
        ./run_skater_single_season_fantasy_points.sh (modify input variables)
"""

import numpy as np
import pandas as pd
import sys
from prettytable import PrettyTable, TableStyle

from nhlpy.nhl_client import NHLClient

try:
    from .query_skater_stats import query_skater_stats
except ImportError:
    from query_skater_stats import query_skater_stats

def skater_single_season_fantasy_points(skater_name,
    season,
    fantasy_points_goals,
    fantasy_points_assists,
    fantasy_points_plusminus,
    fantasy_points_pp_goals,
    fantasy_points_pp_assists,
    fantasy_points_sh_goals,
    fantasy_points_sh_assists,
    fantasy_points_game_winning_goals,
    fantasy_points_shots,
    fantasy_points_hits,
    fantasy_points_blocks,
    fantasy_points_fowins,
    fantasy_points_folosses,
    fantasy_points_pims,
    ):

    """
    Compute and print a single-season fantasy breakdown for one NHL skater.

    Matches ``skater_name`` against ``skaterFullName`` in the ``"summary"``,
    ``"realtime"``, and ``"faceoffwins"`` reports returned by
    ``query_skater_stats(season, season, report_type)``. Power-play assists are
    derived as ``ppPoints - ppGoals`` and shorthanded assists as
    ``shPoints - shGoals``. Prints total fantasy points, games played, fantasy
    points per game, and a ``PrettyTable`` titled
    ``"Fantasy Points Breakdown by Stat"`` (combining face-off wins and losses
    into net face-offs in the table row).

    Args:
        skater_name (str): Exact skater full name matching ``skaterFullName``.
        season (int | str): NHL season identifier passed as both start and end
            season to ``query_skater_stats`` (e.g., ``"20262027"``).
        fantasy_points_goals (float): Fantasy points per goal.
        fantasy_points_assists (float): Fantasy points per assist.
        fantasy_points_plusminus (float): Fantasy points per plus/minus point.
        fantasy_points_pp_goals (float): Bonus fantasy points per power-play
            goal.
        fantasy_points_pp_assists (float): Bonus fantasy points per power-play
            assist.
        fantasy_points_sh_goals (float): Bonus fantasy points per shorthanded
            goal.
        fantasy_points_sh_assists (float): Bonus fantasy points per shorthanded
            assist.
        fantasy_points_game_winning_goals (float): Bonus fantasy points per
            game-winning goal.
        fantasy_points_shots (float): Fantasy points per shot on goal.
        fantasy_points_hits (float): Fantasy points per hit.
        fantasy_points_blocks (float): Fantasy points per blocked shot.
        fantasy_points_fowins (float): Fantasy points per face-off win.
        fantasy_points_folosses (float): Fantasy points per face-off loss.
        fantasy_points_pims (float): Fantasy points per penalty minute.

    Returns:
        float: Unrounded total fantasy points (``tot_fantasy_points``) for the
            matched skater and season.

    Raises:
        UnboundLocalError: Raised at ``return tot_fantasy_points`` if
            ``skater_name`` is not found in ``skater_summary_query``, or if the
            skater is absent from ``skater_realtime_query`` or
            ``skater_faceoffwins_query``.
    """

    skater_to_grab = skater_name

    start_season = season
    end_season = season

    skater_summary_query = query_skater_stats(start_season, end_season, "summary")
    skater_realtime_query = query_skater_stats(start_season, end_season, "realtime")
    skater_faceoffwins_query = query_skater_stats(start_season, end_season, "faceoffwins")

    name_grabbed = "N/A"
    for i in range(len(skater_summary_query)):
        if skater_summary_query[i]["skaterFullName"] == skater_to_grab:
            name_grabbed = skater_summary_query[i]["skaterFullName"]
            season_gamesPlayed = skater_summary_query[i]["gamesPlayed"]
            season_goals = skater_summary_query[i]["goals"]
            season_assists = skater_summary_query[i]["assists"]
            season_plusMinus = skater_summary_query[i]["plusMinus"]
            season_ppGoals = skater_summary_query[i]["ppGoals"]
            season_ppAssists = skater_summary_query[i]["ppPoints"] - skater_summary_query[i]["ppGoals"]
            season_shGoals = skater_summary_query[i]["shGoals"]
            season_shAssists = skater_summary_query[i]["shPoints"] - skater_summary_query[i]["shGoals"]
            season_gameWinningGoals = skater_summary_query[i]["gameWinningGoals"]
            season_shots = skater_summary_query[i]["shots"]
            season_penaltyMinutes = skater_summary_query[i]["penaltyMinutes"]

    for i in range(len(skater_realtime_query)):
        if skater_realtime_query[i]["skaterFullName"] == skater_to_grab:
            #name_grabbed = skater_realtime_query[i]["skaterFullName"]
            season_blockedShots = skater_realtime_query[i]["blockedShots"]
            season_hits = skater_realtime_query[i]["hits"]

    for i in range(len(skater_faceoffwins_query)):
        if skater_faceoffwins_query[i]["skaterFullName"] == skater_to_grab:
            #name_grabbed = skater_faceoffwins_query[i]["skaterFullName"]
            season_totalFaceoffWins = skater_faceoffwins_query[i]["totalFaceoffWins"]
            season_totalFaceoffLosses = skater_faceoffwins_query[i]["totalFaceoffLosses"]

    if name_grabbed == "N/A":
        print("Skater not found: error in defining player name or season")
    else:
        tot_fantasy_points = (season_goals*fantasy_points_goals
            + season_assists*fantasy_points_assists
            + season_plusMinus*fantasy_points_plusminus
            + season_ppGoals*fantasy_points_pp_goals
            + season_ppAssists*fantasy_points_pp_assists
            + season_shGoals*fantasy_points_sh_goals
            + season_shAssists*fantasy_points_sh_assists
            + season_gameWinningGoals*fantasy_points_game_winning_goals
            + season_shots*fantasy_points_shots
            + season_hits*fantasy_points_hits
            + season_blockedShots*fantasy_points_blocks
            + season_totalFaceoffWins*fantasy_points_fowins
            + season_totalFaceoffLosses*fantasy_points_folosses
            + season_penaltyMinutes*fantasy_points_pims
            )
        print(f"\033[1m%s fantasy points = %s\033[0m" % (name_grabbed, round(tot_fantasy_points,2)))
        print(" ")
        print("# of games played = %s" % (season_gamesPlayed))
        print("Fantasy points per game = %s" % (round((tot_fantasy_points/season_gamesPlayed), 2)))
        print(" ")
        print(" ")
        table = PrettyTable(['Stat Name', 'Total Stats', 'Fantasy Points', 'Stats / Game', 'Fantasy Points / Game'])
        table.title = "Fantasy Points Breakdown by Stat"
        table.add_row(['Goals', season_goals, round((season_goals*fantasy_points_goals), 2), round(season_goals/season_gamesPlayed, 2), round((season_goals*fantasy_points_goals)/season_gamesPlayed, 2)])
        table.add_row(['Assists', season_assists, round((season_assists*fantasy_points_assists), 2), round(season_assists/season_gamesPlayed, 2), round((season_assists*fantasy_points_assists)/season_gamesPlayed, 2)])
        table.add_row(['Plus/Minus', season_plusMinus, round((season_plusMinus*fantasy_points_plusminus), 2), round(season_plusMinus/season_gamesPlayed, 2), round((season_plusMinus*fantasy_points_plusminus)/season_gamesPlayed, 2)])
        table.add_row(['Bonus for PP Goals', season_ppGoals, round((season_ppGoals*fantasy_points_pp_goals), 2), round(season_ppGoals/season_gamesPlayed, 2), round((season_ppGoals*fantasy_points_pp_goals)/season_gamesPlayed, 2)])
        table.add_row(['Bonus for PP Assists', season_ppAssists, round((season_ppAssists*fantasy_points_pp_assists), 2), round(season_ppAssists/season_gamesPlayed, 2), round((season_ppAssists*fantasy_points_pp_assists)/season_gamesPlayed, 2)])
        table.add_row(['Bonus for SH Goals', season_shGoals, round((season_shGoals*fantasy_points_sh_goals), 2), round(season_shGoals/season_gamesPlayed, 2), round((season_shGoals*fantasy_points_sh_goals)/season_gamesPlayed, 2)])
        table.add_row(['Bonus for SH Assists', season_shAssists, round((season_shAssists*fantasy_points_sh_assists), 2), round(season_shAssists/season_gamesPlayed, 2), round((season_shAssists*fantasy_points_sh_assists)/season_gamesPlayed, 2)])
        table.add_row(['Bonus for Game Winning Goals', season_gameWinningGoals, round((season_gameWinningGoals*fantasy_points_game_winning_goals), 2), round(season_gameWinningGoals/season_gamesPlayed, 2), round((season_gameWinningGoals*fantasy_points_game_winning_goals)/season_gamesPlayed, 2)])
        table.add_row(['Shots', season_shots, round((season_shots*fantasy_points_shots), 2), round(season_shots/season_gamesPlayed, 2), round((season_shots*fantasy_points_shots)/season_gamesPlayed, 2)])
        table.add_row(['Hits', season_hits, round((season_hits*fantasy_points_hits), 2), round(season_hits/season_gamesPlayed, 2), round((season_hits*fantasy_points_hits)/season_gamesPlayed, 2)])
        table.add_row(['Blocks', season_blockedShots, round((season_blockedShots*fantasy_points_blocks), 2), round(season_blockedShots/season_gamesPlayed, 2), round((season_blockedShots*fantasy_points_blocks)/season_gamesPlayed, 2)])
        table.add_row(['Face-offs', (season_totalFaceoffWins-season_totalFaceoffLosses), round(((season_totalFaceoffWins*fantasy_points_fowins)+(season_totalFaceoffLosses*fantasy_points_folosses)), 2), round((season_totalFaceoffWins-season_totalFaceoffLosses)/season_gamesPlayed, 2), round(((season_totalFaceoffWins*fantasy_points_fowins)+(season_totalFaceoffLosses*fantasy_points_folosses))/season_gamesPlayed, 2)])
        table.add_row(['PIMs', season_penaltyMinutes, round((season_penaltyMinutes*fantasy_points_pims), 2), round(season_penaltyMinutes/season_gamesPlayed, 2), round((season_penaltyMinutes*fantasy_points_pims)/season_gamesPlayed, 2)])
        #table.add_divider()
        #table.set_style(DOUBLE_BORDER)
        print(table)

    return tot_fantasy_points


if __name__ == "__main__":

    skater_total_fantasy_points = skater_single_season_fantasy_points(
        sys.argv[1],
        sys.argv[2],
        float(sys.argv[3]),
        float(sys.argv[4]),
        float(sys.argv[5]),
        float(sys.argv[6]),
        float(sys.argv[7]),
        float(sys.argv[8]),
        float(sys.argv[9]),
        float(sys.argv[10]),
        float(sys.argv[11]),
        float(sys.argv[12]),
        float(sys.argv[13]),
        float(sys.argv[14]),
        float(sys.argv[15]),
        float(sys.argv[16]),
        )
