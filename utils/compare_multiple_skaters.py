"""
Compare season statistics and fantasy points across multiple NHL skaters.

Queries ``summary``, ``realtime``, and ``faceoffwins`` skater reports via
``query_skater_stats`` for a single NHL season, computes season totals,
per-game rates, per-60-minute rates, and weighted fantasy point totals, and
prints two ``PrettyTable`` comparison tables to stdout.

Arguments:
    skater_names (str): Comma-separated full skater names passed via
        ``sys.argv[1]`` (for example, ``"Connor McDavid,Leon Draisaitl"``).
    season (str): NHL season identifier passed via ``sys.argv[2]`` (for
        example, ``"20252026"``).
    fantasy_weights (float): Fourteen fantasy point weights passed via
        ``sys.argv[3]`` through ``sys.argv[16]`` in order: goals, assists,
        plus/minus, power-play goals, power-play assists, short-handed goals,
        short-handed assists, game-winning goals, shots, hits, blocked shots,
        faceoff wins, faceoff losses, and penalty minutes.

Ways to run script:
    Command-line usage:
        python compare_multiple_skaters.py "<skater_1>,<skater_2>" "<season>" \\
            <goals> <assists> <plusminus> <pp_goals> <pp_assists> \\
            <sh_goals> <sh_assists> <gwg> <shots> <hits> <blocks> \\
            <fowins> <folosses> <pims>

    Use bash script submit_scripts/run_compare_multiple_skaters.sh
        ./run_compare_multiple_skaters.sh (modify input variables)
"""

import numpy as np
import pandas as pd
import sys
from prettytable import PrettyTable, TableStyle

from nhlpy.nhl_client import NHLClient

try:
    from .query_skater_stats import query_skater_stats
    from .helper_scripts import format_table_stats
except ImportError:
    from query_skater_stats import query_skater_stats
    from helper_scripts import format_table_stats


def compare_multiple_skaters(skater_names,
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
    Compare season statistics and fantasy points for multiple NHL skaters.

    Fetches ``summary``, ``realtime``, and ``faceoffwins`` skater reports for
    the specified season, calculates total, per-game, and per-60-minute values
    along with weighted fantasy point totals, and prints two ``PrettyTable``
    summaries to stdout.

    Args:
        skater_names (list[str]): Full skater names matching each report's
            ``skaterFullName`` field.
        season (str): NHL season identifier passed as both start and end season
            to ``query_skater_stats``.
        fantasy_points_goals (float): Fantasy point weight per goal.
        fantasy_points_assists (float): Fantasy point weight per assist.
        fantasy_points_plusminus (float): Fantasy point weight per plus/minus.
        fantasy_points_pp_goals (float): Fantasy point weight per power-play
            goal.
        fantasy_points_pp_assists (float): Fantasy point weight per power-play
            assist.
        fantasy_points_sh_goals (float): Fantasy point weight per short-handed
            goal.
        fantasy_points_sh_assists (float): Fantasy point weight per
            short-handed assist.
        fantasy_points_game_winning_goals (float): Fantasy point weight per
            game-winning goal.
        fantasy_points_shots (float): Fantasy point weight per shot on goal.
        fantasy_points_hits (float): Fantasy point weight per hit.
        fantasy_points_blocks (float): Fantasy point weight per blocked shot.
        fantasy_points_fowins (float): Fantasy point weight per faceoff win.
        fantasy_points_folosses (float): Fantasy point weight per faceoff loss.
        fantasy_points_pims (float): Fantasy point weight per penalty minute.

    Returns:
        None: Prints the fantasy comparison and full stat comparison tables.
    """

    start_season = season
    end_season = season

    skater_summary_query = query_skater_stats(start_season, end_season, "summary")
    skater_realtime_query = query_skater_stats(start_season, end_season, "realtime")
    skater_faceoffwins_query = query_skater_stats(start_season, end_season, "faceoffwins")

    skater_names_grabbed = ["N/A"] * len(skater_names)
    skater_season_gamesPlayed = np.zeros(len(skater_names))
    skater_season_timeOnIcePerGame = np.zeros(len(skater_names))
    skater_season_timeOnIcePerGame_min = np.zeros(len(skater_names))
    skater_season_goals = np.zeros(len(skater_names))
    skater_season_assists = np.zeros(len(skater_names))
    skater_season_plusMinus = np.zeros(len(skater_names))
    skater_season_ppGoals = np.zeros(len(skater_names))
    skater_season_ppAssists = np.zeros(len(skater_names))
    skater_season_shGoals = np.zeros(len(skater_names))
    skater_season_shAssists = np.zeros(len(skater_names))
    skater_season_gameWinningGoals = np.zeros(len(skater_names))
    skater_season_shots = np.zeros(len(skater_names))
    skater_season_penaltyMinutes = np.zeros(len(skater_names))
    skater_season_blockedShots = np.zeros(len(skater_names))
    skater_season_hits = np.zeros(len(skater_names))
    skater_season_totalFaceoffWins = np.zeros(len(skater_names))
    skater_season_totalFaceoffLosses = np.zeros(len(skater_names))

    for name in range(len(skater_names)):
        for i in range(len(skater_summary_query)):
            if skater_summary_query[i]["skaterFullName"] == skater_names[name]:
                skater_names_grabbed[name] = skater_summary_query[i]["skaterFullName"]
                skater_season_timeOnIcePerGame[name] = skater_summary_query[i]["timeOnIcePerGame"]
                skater_season_timeOnIcePerGame_min[name] = round(skater_summary_query[i]["timeOnIcePerGame"]/60., 2)
                skater_season_gamesPlayed[name] = skater_summary_query[i]["gamesPlayed"]
                skater_season_goals[name] = skater_summary_query[i]["goals"]
                skater_season_assists[name] = skater_summary_query[i]["assists"]
                skater_season_plusMinus[name] = skater_summary_query[i]["plusMinus"]
                skater_season_ppGoals[name] = skater_summary_query[i]["ppGoals"]
                skater_season_ppAssists[name] = skater_summary_query[i]["ppPoints"] - skater_summary_query[i]["ppGoals"]
                skater_season_shGoals[name] = skater_summary_query[i]["shGoals"]
                skater_season_shAssists[name] = skater_summary_query[i]["shPoints"] - skater_summary_query[i]["shGoals"]
                skater_season_gameWinningGoals[name] = skater_summary_query[i]["gameWinningGoals"]
                skater_season_shots[name] = skater_summary_query[i]["shots"]
                skater_season_penaltyMinutes[name] = skater_summary_query[i]["penaltyMinutes"]

        for i in range(len(skater_realtime_query)):
            if skater_realtime_query[i]["skaterFullName"] == skater_names[name]:
                skater_season_blockedShots[name] = skater_realtime_query[i]["blockedShots"]
                skater_season_hits[name] = skater_realtime_query[i]["hits"]

        for i in range(len(skater_faceoffwins_query)):
            if skater_faceoffwins_query[i]["skaterFullName"] == skater_names[name]:
                skater_season_totalFaceoffWins[name] = skater_faceoffwins_query[i]["totalFaceoffWins"]
                skater_season_totalFaceoffLosses[name] = skater_faceoffwins_query[i]["totalFaceoffLosses"]

        # get the stat / game
        skater_season_goals_per_game = np.zeros(len(skater_names))
        skater_season_assists_per_game = np.zeros(len(skater_names))
        skater_season_plusMinus_per_game = np.zeros(len(skater_names))
        skater_season_ppGoals_per_game = np.zeros(len(skater_names))
        skater_season_ppAssists_per_game = np.zeros(len(skater_names))
        skater_season_shGoals_per_game = np.zeros(len(skater_names))
        skater_season_shAssists_per_game = np.zeros(len(skater_names))
        skater_season_gameWinningGoals_per_game = np.zeros(len(skater_names))
        skater_season_shots_per_game = np.zeros(len(skater_names))
        skater_season_penaltyMinutes_per_game = np.zeros(len(skater_names))
        skater_season_blockedShots_per_game = np.zeros(len(skater_names))
        skater_season_hits_per_game = np.zeros(len(skater_names))
        skater_season_totalFaceoffWins_per_game = np.zeros(len(skater_names))
        skater_season_totalFaceoffLosses_per_game = np.zeros(len(skater_names))
        skater_season_penaltyMinutes_per_game = np.zeros(len(skater_names))

        # get the stat / 60 minutes
        skater_season_goals_per_60min = np.zeros(len(skater_names))
        skater_season_assists_per_60min = np.zeros(len(skater_names))
        skater_season_plusMinus_per_60min = np.zeros(len(skater_names))
        skater_season_ppGoals_per_60min = np.zeros(len(skater_names))
        skater_season_ppAssists_per_60min = np.zeros(len(skater_names))
        skater_season_shGoals_per_60min = np.zeros(len(skater_names))
        skater_season_shAssists_per_60min = np.zeros(len(skater_names))
        skater_season_gameWinningGoals_per_60min = np.zeros(len(skater_names))
        skater_season_shots_per_60min = np.zeros(len(skater_names))
        skater_season_penaltyMinutes_per_60min = np.zeros(len(skater_names))
        skater_season_blockedShots_per_60min = np.zeros(len(skater_names))
        skater_season_hits_per_60min = np.zeros(len(skater_names))
        skater_season_totalFaceoffWins_per_60min = np.zeros(len(skater_names))
        skater_season_totalFaceoffLosses_per_60min = np.zeros(len(skater_names))
        skater_season_penaltyMinutes_per_60min = np.zeros(len(skater_names))

        skater_names_tot_fantasy_points = np.zeros(len(skater_names))
        skater_names_fantasy_points_per_game = np.zeros(len(skater_names))

    for name in range(len(skater_names)):
        if skater_names[name] == "N/A":
            print("Skater %s not found: error in defining player name or season" % (skater_names[name]))
        else:
            skater_names_tot_fantasy_points[name] = (skater_season_goals[name]*fantasy_points_goals
                + skater_season_assists[name]*fantasy_points_assists
                + skater_season_plusMinus[name]*fantasy_points_plusminus
                + skater_season_ppGoals[name]*fantasy_points_pp_goals
                + skater_season_ppAssists[name]*fantasy_points_pp_assists
                + skater_season_shGoals[name]*fantasy_points_sh_goals
                + skater_season_shAssists[name]*fantasy_points_sh_assists
                + skater_season_gameWinningGoals[name]*fantasy_points_game_winning_goals
                + skater_season_shots[name]*fantasy_points_shots
                + skater_season_hits[name]*fantasy_points_hits
                + skater_season_blockedShots[name]*fantasy_points_blocks
                + skater_season_totalFaceoffWins[name]*fantasy_points_fowins
                + skater_season_totalFaceoffLosses[name]*fantasy_points_folosses
                + skater_season_penaltyMinutes[name]*fantasy_points_pims
                )
            skater_names_fantasy_points_per_game[name] = round(skater_names_tot_fantasy_points[name]/skater_season_gamesPlayed[name], 2)

            # get stats per game
            skater_season_goals_per_game[name] = round(skater_season_goals[name]/skater_season_gamesPlayed[name], 2)
            skater_season_assists_per_game[name] = round(skater_season_assists[name]/skater_season_gamesPlayed[name], 2)
            skater_season_plusMinus_per_game[name] = round(skater_season_plusMinus[name]/skater_season_gamesPlayed[name], 2)
            skater_season_ppGoals_per_game[name] = round(skater_season_ppGoals[name]/skater_season_gamesPlayed[name], 2)
            skater_season_ppAssists_per_game[name] = round(skater_season_ppAssists[name]/skater_season_gamesPlayed[name], 2)
            skater_season_shGoals_per_game[name] = round(skater_season_shGoals[name]/skater_season_gamesPlayed[name], 2)
            skater_season_shAssists_per_game[name] = round(skater_season_shAssists[name]/skater_season_gamesPlayed[name], 2)
            skater_season_gameWinningGoals_per_game[name] = round(skater_season_gameWinningGoals[name]/skater_season_gamesPlayed[name], 2)
            skater_season_shots_per_game[name] = round(skater_season_shots[name]/skater_season_gamesPlayed[name], 2)
            skater_season_hits_per_game[name] = round(skater_season_hits[name]/skater_season_gamesPlayed[name], 2)
            skater_season_blockedShots_per_game[name] = round(skater_season_blockedShots[name]/skater_season_gamesPlayed[name], 2)
            skater_season_totalFaceoffWins_per_game[name] = round(skater_season_totalFaceoffWins[name]/skater_season_gamesPlayed[name], 2)
            skater_season_totalFaceoffLosses_per_game[name] = round(skater_season_totalFaceoffLosses[name]/skater_season_gamesPlayed[name], 2)
            skater_season_penaltyMinutes_per_game[name] = round(skater_season_penaltyMinutes[name]/skater_season_gamesPlayed[name], 2)

            # get stats per 60 minutes
            skater_season_goals_per_60min[name] = round(60.*skater_season_goals_per_game[name]/skater_season_timeOnIcePerGame_min[name], 2)
            skater_season_assists_per_60min[name] = round(60.*skater_season_assists_per_game[name]/skater_season_timeOnIcePerGame_min[name], 2)
            skater_season_plusMinus_per_60min[name] = round(60.*skater_season_plusMinus_per_game[name]/skater_season_timeOnIcePerGame_min[name], 2)
            skater_season_ppGoals_per_60min[name] = round(60.*skater_season_ppGoals_per_game[name]/skater_season_timeOnIcePerGame_min[name], 2)
            skater_season_ppAssists_per_60min[name] = round(60.*skater_season_ppAssists_per_game[name]/skater_season_timeOnIcePerGame_min[name], 2)
            skater_season_shGoals_per_60min[name] = round(60.*skater_season_shGoals_per_game[name]/skater_season_timeOnIcePerGame_min[name], 2)
            skater_season_shAssists_per_60min[name] = round(60.*skater_season_shAssists_per_game[name]/skater_season_timeOnIcePerGame_min[name], 2)
            skater_season_gameWinningGoals_per_60min[name] = round(60.*skater_season_gameWinningGoals_per_game[name]/skater_season_timeOnIcePerGame_min[name], 2)
            skater_season_shots_per_60min[name] = round(60.*skater_season_shots_per_game[name]/skater_season_timeOnIcePerGame_min[name], 2)
            skater_season_hits_per_60min[name] = round(60.*skater_season_hits_per_game[name]/skater_season_timeOnIcePerGame_min[name], 2)
            skater_season_blockedShots_per_60min[name] = round(60.*skater_season_blockedShots_per_game[name]/skater_season_timeOnIcePerGame_min[name], 2)
            skater_season_totalFaceoffWins_per_60min[name] = round(60.*skater_season_totalFaceoffWins_per_game[name]/skater_season_timeOnIcePerGame_min[name], 2)
            skater_season_totalFaceoffLosses_per_60min[name] = round(60.*skater_season_totalFaceoffLosses_per_game[name]/skater_season_timeOnIcePerGame_min[name], 2)
            skater_season_penaltyMinutes_per_60min[name] = round(60.*skater_season_penaltyMinutes_per_game[name]/skater_season_timeOnIcePerGame_min[name], 2)

    skater_names_grabbed.insert(0, "Stat")

    fp_table_headers = [
        f"\033[1m{skater_names_grabbed[i]}\033[0m" for i in range(len(skater_names_grabbed))
    ]

    # Initialize PrettyTable with the dynamic headers
    fp_table = PrettyTable(fp_table_headers)
    fp_table.title = "\033[1mPlayer Fantasy Comparison\033[0m"

    table_fantasy_points_total = format_table_stats(skater_names_tot_fantasy_points, "Total Fantasy Points")
    fp_table.add_row(table_fantasy_points_total)

    table_fantasy_points_total = format_table_stats(skater_names_fantasy_points_per_game, "# of Fantasy Points per Game")
    fp_table.add_row(table_fantasy_points_total)

    print(fp_table)


    stats_headers = [
    f"\033[1m{skater_names_grabbed[i]}\033[0m" for i in range(len(skater_names_grabbed))
]

    # Initialize PrettyTable with the dynamic headers
    stats_table = PrettyTable(stats_headers)
    stats_table.title = "\033[1mPlayer Stats Comparison\033[0m"

    # games played
    table_season_games_played_total = format_table_stats(skater_season_gamesPlayed, "Games Played")
    stats_table.add_row(table_season_games_played_total)
    # average TOI
    table_season_toi_per_game = format_table_stats(skater_season_timeOnIcePerGame_min, "Average TOI")
    stats_table.add_row(table_season_toi_per_game)
    # goals
    stats_table.add_divider()
    table_season_goals_total = format_table_stats(skater_season_goals, "Total Goals")
    stats_table.add_row(table_season_goals_total)
    table_season_goals_per_game = format_table_stats(skater_season_goals_per_game, "# of Goals per Game")
    stats_table.add_row(table_season_goals_per_game)
    table_season_goals_per_60min = format_table_stats(skater_season_goals_per_60min, "# of Goals per 60 minutes")
    stats_table.add_row(table_season_goals_per_60min)
    # assists
    stats_table.add_divider()
    table_season_assists_total = format_table_stats(skater_season_assists, "Total Assists")
    stats_table.add_row(table_season_assists_total)
    table_season_assists_per_game = format_table_stats(skater_season_assists_per_game, "# of Assists per Game")
    stats_table.add_row(table_season_assists_per_game)
    table_season_assists_per_60min = format_table_stats(skater_season_assists_per_60min, "# of Assists per 60 minutes")
    stats_table.add_row(table_season_assists_per_60min)
    # +/-
    stats_table.add_divider()
    table_season_plusMinus_total = format_table_stats(skater_season_plusMinus, "Season +/-")
    stats_table.add_row(table_season_plusMinus_total)
    table_season_plusMinus_per_game = format_table_stats(skater_season_plusMinus_per_game, "Average +/- per Game")
    stats_table.add_row(table_season_plusMinus_per_game)
    table_season_plusMinus_per_60min = format_table_stats(skater_season_plusMinus_per_60min, "Average +/- per 60 minutes")
    stats_table.add_row(table_season_plusMinus_per_60min)
    # PP Goals
    stats_table.add_divider()
    table_season_ppGoals_total = format_table_stats(skater_season_ppGoals, "Season PP Goals")
    stats_table.add_row(table_season_ppGoals_total)
    table_season_ppGoals_per_game = format_table_stats(skater_season_ppGoals_per_game, "Average PP Goals per Game")
    stats_table.add_row(table_season_ppGoals_per_game)
    table_season_ppGoals_per_60min = format_table_stats(skater_season_ppGoals_per_60min, "Average # of PP Goals per 60 minutes")
    stats_table.add_row(table_season_ppGoals_per_60min)
    # PP Assists
    stats_table.add_divider()
    table_season_ppAssists_total = format_table_stats(skater_season_ppAssists, "Season PP Assists")
    stats_table.add_row(table_season_ppAssists_total)
    table_season_ppAssists_per_game = format_table_stats(skater_season_ppAssists_per_game, "Average PP Assists per Game")
    stats_table.add_row(table_season_ppAssists_per_game)
    table_season_ppAssists_per_60min = format_table_stats(skater_season_ppAssists_per_60min, "Average # of PP Assists per 60 minutes")
    stats_table.add_row(table_season_ppAssists_per_60min)
    # SH Goals
    stats_table.add_divider()
    table_season_shGoals_total = format_table_stats(skater_season_shGoals, "Season SH Goals")
    stats_table.add_row(table_season_shGoals_total)
    table_season_shGoals_per_game = format_table_stats(skater_season_shGoals_per_game, "Average SH Goals per Game")
    stats_table.add_row(table_season_shGoals_per_game)
    table_season_shGoals_per_60min = format_table_stats(skater_season_shGoals_per_60min, "# of SH Goals per 60 minutes")
    stats_table.add_row(table_season_shGoals_per_60min)
    # SH Assists
    stats_table.add_divider()
    table_season_shAssists_total = format_table_stats(skater_season_shAssists, "Season SH Assists")
    stats_table.add_row(table_season_shAssists_total)
    table_season_shAssists_per_game = format_table_stats(skater_season_shAssists_per_game, "Average SH Assists per Game")
    stats_table.add_row(table_season_shAssists_per_game)
    table_season_shAssists_per_60min = format_table_stats(skater_season_shAssists_per_60min, "Average # of SH Assists per 60 minutes")
    stats_table.add_row(table_season_shAssists_per_60min)
    # Game Winning Goals
    stats_table.add_divider()
    table_season_gameWinningGoals_total = format_table_stats(skater_season_gameWinningGoals, "Season Game Winning Goals")
    stats_table.add_row(table_season_gameWinningGoals_total)
    table_season_gameWinningGoals_per_game = format_table_stats(skater_season_gameWinningGoals_per_game, "Average # of Game Winning Goals per Game")
    stats_table.add_row(table_season_gameWinningGoals_per_game)
    table_season_gameWinningGoals_per_60min = format_table_stats(skater_season_gameWinningGoals_per_60min, "Average # of Game Winning Goals per 60 minutes")
    stats_table.add_row(table_season_gameWinningGoals_per_60min)
    # Shots
    stats_table.add_divider()
    table_season_shots_total = format_table_stats(skater_season_shots, "Season Shots")
    stats_table.add_row(table_season_shots_total)
    table_season_shots_per_game = format_table_stats(skater_season_shots_per_game, "Average # of Shots per Game")
    stats_table.add_row(table_season_shots_per_game)
    table_season_shots_per_60min = format_table_stats(skater_season_shots_per_60min, "Average # of Shots per 60 minutes")
    stats_table.add_row(table_season_shots_per_60min)
    # Hits
    stats_table.add_divider()
    table_season_hits_total = format_table_stats(skater_season_hits, "Season Hits")
    stats_table.add_row(table_season_hits_total)
    table_season_hits_per_game = format_table_stats(skater_season_hits_per_game, "Average # of Hits per Game")
    stats_table.add_row(table_season_hits_per_game)
    table_season_hits_per_60min = format_table_stats(skater_season_hits_per_60min, "Average # of Hits per 60 minutes")
    stats_table.add_row(table_season_hits_per_60min)
    # Blocked Shots
    stats_table.add_divider()
    table_season_blockedShots_total = format_table_stats(skater_season_blockedShots, "Season Blocked Shots")
    stats_table.add_row(table_season_blockedShots_total)
    table_season_blockedShots_per_game = format_table_stats(skater_season_blockedShots_per_game, "Average # of Blocked Shots per Game")
    stats_table.add_row(table_season_blockedShots_per_game)
    table_season_blockedShots_per_60min = format_table_stats(skater_season_blockedShots_per_60min, "Average # of Blocked Shots per 60 minutes")
    stats_table.add_row(table_season_blockedShots_per_60min)
    # FO Wins
    stats_table.add_divider()
    table_season_totalFaceoffWins_total = format_table_stats(skater_season_totalFaceoffWins, "Season FO Wins")
    stats_table.add_row(table_season_totalFaceoffWins_total)
    table_season_totalFaceoffWins_per_game = format_table_stats(skater_season_totalFaceoffWins_per_game, "Average # of FO Wins per Game")
    stats_table.add_row(table_season_totalFaceoffWins_per_game)
    table_season_totalFaceoffWins_per_60min = format_table_stats(skater_season_totalFaceoffWins_per_60min, "Average # of FO Wins per 60 minutes")
    stats_table.add_row(table_season_totalFaceoffWins_per_60min)
    # FO Loses
    stats_table.add_divider()
    table_season_totalFaceoffLosses_total = format_table_stats(skater_season_totalFaceoffLosses, "Season FO Losses")
    stats_table.add_row(table_season_totalFaceoffLosses_total)
    table_season_totalFaceoffLosses_per_game = format_table_stats(skater_season_totalFaceoffLosses_per_game, "Average # of FO Losses per Game")
    stats_table.add_row(table_season_totalFaceoffLosses_per_game)
    table_season_totalFaceoffLosses_per_60min = format_table_stats(skater_season_totalFaceoffLosses_per_60min, "Average # of FO Losses per 60 minutes")
    stats_table.add_row(table_season_totalFaceoffLosses_per_60min)
    # PIMs
    stats_table.add_divider()
    table_season_penaltyMinutes_total = format_table_stats(skater_season_penaltyMinutes, "Season PIMs")
    stats_table.add_row(table_season_penaltyMinutes_total)
    table_season_penaltyMinutes_per_game = format_table_stats(skater_season_penaltyMinutes_per_game, "Average # of PIMs per Game")
    stats_table.add_row(table_season_penaltyMinutes_per_game)
    table_season_penaltyMinutes_per_60min = format_table_stats(skater_season_penaltyMinutes_per_60min, "Average # of PIMs per 60 minutes")
    stats_table.add_row(table_season_penaltyMinutes_per_60min)

    print(stats_table)



if __name__ == "__main__":

    names = [item.strip() for item in sys.argv[1].split(",") if item.strip()]

    compare_multiple_skaters(
        names,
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
