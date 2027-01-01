"""
Cluster NHL skaters into 10 single-season performance tiers.

Merges ``summary``, ``realtime``, and ``faceoffwins`` skater reports via
``query_skater_stats`` for one NHL season, filters by position code, clusters
skaters into 10 ordered tiers (Tier 1 highest to Tier 10 lowest) using
``KMeans``, displays a scatter plot, and prints a ``PrettyTable`` per tier to
stdout.

Arguments:
    season (str): Eight-digit NHL season identifier passed via ``sys.argv[1]``
        (for example, ``"20252026"``).
    fantasy_weights (float): Fourteen fantasy point weights passed via
        ``sys.argv[2]`` through ``sys.argv[15]`` in order: goals, assists,
        plus/minus, power-play goals, power-play assists, short-handed goals,
        short-handed assists, game-winning goals, shots, hits, blocked shots,
        faceoff wins, faceoff losses, and penalty minutes.
    stat_for_tiering (str): Column name passed via ``sys.argv[16]`` used to
        fit the 10-cluster ``KMeans`` model (for example,
        ``"fantasy_points_per_game"``).
    positions (str): Comma-separated ``positionCode`` values passed via
        ``sys.argv[17]`` (for example, ``"C,L,R"``).

Ways to run script:
    Command-line usage:
        python skater_single_season_tiers.py "<season>" \\
            <goals> <assists> <plusminus> <pp_goals> <pp_assists> \\
            <sh_goals> <sh_assists> <gwg> <shots> <hits> <blocks> \\
            <fowins> <folosses> <pims> "<stat_for_tiering>" "<positions>"

    Use bash script submit_scripts/run_compare_multiple_skaters.sh
        ./run_compare_multiple_skaters.sh (modify input variables)
"""


import numpy as np
import pandas as pd
import sys
from prettytable import PrettyTable, TableStyle
from IPython.display import display, HTML

import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
import matplotlib.colors as mcolors
from matplotlib import rc
plt.rcParams.update({'font.size':22})

from sklearn.cluster import KMeans

from nhlpy.nhl_client import NHLClient

try:
    from .query_skater_stats import query_skater_stats
except ImportError:
    from query_skater_stats import query_skater_stats


def skater_single_season_tiers(season,
    fp_goals,
    fp_assists,
    fp_plusminus,
    fp_pp_goals,
    fp_pp_assists,
    fp_sh_goals,
    fp_sh_assists,
    fp_game_winning_goals,
    fp_shots,
    fp_hits,
    fp_blocks,
    fp_fowins,
    fp_folosses,
    fp_pims,
    stat_for_tiering,
    positions_to_tier,
    ):

    """
    Group NHL skaters into 10 ordered tiers for a single season.

    Fetches and merges ``summary``, ``realtime``, and ``faceoffwins`` skater
    reports on ``playerId``, keeps skaters matching ``positions_to_tier``, fits
    ``KMeans(n_clusters=10, random_state=71)`` on ``stat_for_tiering``,
    plots the tiers, and prints a ``PrettyTable`` for each tier.

    Args:
        season (str): NHL season identifier passed as both start and end season
            to ``query_skater_stats``.
        fp_goals (float): Fantasy point weight per goal.
        fp_assists (float): Fantasy point weight per assist.
        fp_plusminus (float): Fantasy point weight per plus/minus.
        fp_pp_goals (float): Fantasy point weight per power-play goal.
        fp_pp_assists (float): Fantasy point weight per power-play assist.
        fp_sh_goals (float): Fantasy point weight per short-handed goal.
        fp_sh_assists (float): Fantasy point weight per short-handed assist.
        fp_game_winning_goals (float): Fantasy point weight per game-winning
            goal.
        fp_shots (float): Fantasy point weight per shot on goal.
        fp_hits (float): Fantasy point weight per hit.
        fp_blocks (float): Fantasy point weight per blocked shot.
        fp_fowins (float): Fantasy point weight per faceoff win.
        fp_folosses (float): Fantasy point weight per faceoff loss.
        fp_pims (float): Fantasy point weight per penalty minute.
        stat_for_tiering (str): DataFrame column name used as the 1D input
            feature for ``KMeans`` clustering and vertical scatter axis.
        positions_to_tier (list[str]): Position codes to include when filtering
            the ``positionCode`` column.

    Returns:
        pandas.DataFrame: Merged skater DataFrame sorted descending by
        ``fantasy_points_per_game``, including ``fantasy_points``,
        ``fantasy_points_per_game``, ``cluster_seed``, and ``cluster_num``
        (``1`` for the highest cluster center through ``10`` for the lowest).
    """

    start_season = season
    end_season = season

    skater_summary_query = query_skater_stats(start_season, end_season, "summary")
    df_skater_summary_query = pd.DataFrame(skater_summary_query)
    df_skater_summary_query = df_skater_summary_query.sort_values(by='playerId')

    skater_realtime_query = query_skater_stats(start_season, end_season, "realtime")
    df_skater_realtime_query = pd.DataFrame(skater_realtime_query)
    df_skater_realtime_query = df_skater_realtime_query.sort_values(by='playerId')

    skater_faceoffwins_query = query_skater_stats(start_season, end_season, "faceoffwins")
    df_skater_faceoffwins_query = pd.DataFrame(skater_faceoffwins_query)
    df_skater_faceoffwins_query = df_skater_faceoffwins_query.sort_values(by='playerId')

    # merge the dataframes
    df_merge1 = pd.merge(df_skater_summary_query, df_skater_realtime_query, on='playerId', suffixes=('', '_drop'))
    df_merge1 = df_merge1.drop(columns=[col for col in df_merge1.columns if col.endswith('_drop')])

    # more merges if needed

    # final merge
    df_skater_stats = pd.merge(df_merge1, df_skater_faceoffwins_query, on='playerId', suffixes=('', '_drop'))
    df_skater_stats = df_skater_stats.drop(columns=[col for col in df_skater_stats.columns if col.endswith('_drop')])

    # grab only the positions wanted
    df_skater_stats = df_skater_stats[df_skater_stats["positionCode"].isin(positions_to_tier)]

    # calculate total fantasy points
    tot_fantasy_points = (df_skater_stats["goals"]*fp_goals
        + df_skater_stats["assists"]*fp_assists
        + df_skater_stats["plusMinus"]*fp_plusminus
        + df_skater_stats["ppGoals"]*fp_pp_goals
        + (df_skater_stats["ppPoints"]-df_skater_stats["ppGoals"])*fp_pp_assists
        + df_skater_stats["shGoals"]*fp_sh_goals
        + (df_skater_stats["shPoints"]-df_skater_stats["shGoals"])*fp_sh_assists
        + df_skater_stats["gameWinningGoals"]*fp_game_winning_goals
        + df_skater_stats["shots"]*fp_shots
        + df_skater_stats["hits"]*fp_hits
        + df_skater_stats["blockedShots"]*fp_blocks
        + df_skater_stats["totalFaceoffWins"]*fp_fowins
        + df_skater_stats["totalFaceoffLosses"]*fp_folosses
        + df_skater_stats["penaltyMinutes"]*fp_pims
    )

    df_skater_stats["fantasy_points"] = tot_fantasy_points
    df_skater_stats["fantasy_points_per_game"] = df_skater_stats["fantasy_points"]/df_skater_stats["gamesPlayed"]

    # remove players that barely got any fantasy points
    df_skater_stats = df_skater_stats[df_skater_stats["fantasy_points"] >= 100.0]

    X_data = df_skater_stats[[stat_for_tiering]]
    kmeans = KMeans(n_clusters=10, random_state=71)
    df_skater_stats['cluster_seed'] = kmeans.fit_predict(X_data)

    # Sort cluster centers and get the index mapping
    # We use .mean(axis=1) to get a sorting scalar if data is multi-dimensional
    idx = np.argsort(kmeans.cluster_centers_.sum(axis=1))

    # Create a lookup array to remap the old labels to the sorted order
    lut = np.zeros_like(idx)
    lut[idx] = np.arange(len(idx))

    # Apply the mapping to the original labels
    ordered_labels = lut[kmeans.labels_]

    df_skater_stats['cluster_num'] = 10 - ordered_labels

    df_skater_stats_fp_sort = df_skater_stats.sort_values(by='fantasy_points_per_game', ascending=False)

    #cmap_colors = ['maroon', 'tab:red', 'orange', 'blueviolet', 'magenta', 'black', 'grey', 'cyan', 'blue', 'tab:green']
    cmap_colors = ['tab:green', 'blue', 'cyan', 'grey', 'black', 'magenta', 'blueviolet', 'orange', 'tab:red', 'maroon']
    cmap = mcolors.ListedColormap(cmap_colors)


    scatter = plt.scatter(df_skater_stats_fp_sort['skaterFullName'], df_skater_stats_fp_sort[stat_for_tiering], c=df_skater_stats_fp_sort['cluster_num'], cmap=cmap)
    #plt.xticks(rotation=45, ha='right')
    plt.xticks([])
    plt.title(stat_for_tiering)

    handles, labels = scatter.legend_elements(prop="colors")
    custom_labels = np.unique(df_skater_stats_fp_sort['cluster_num'].values)
    plt.legend(handles, custom_labels, title="Tiers", frameon=False, bbox_to_anchor=(1.05, 1.2), loc='upper left')

    plt.show()

    # print tables of player names
    for i in range(len(np.unique(df_skater_stats_fp_sort['cluster_num'].values))):

        tier_table_headers = ["Player Name", stat_for_tiering]
        tier_table = PrettyTable(tier_table_headers)
        tier_table.title = "\033[1m Tier %s \033[0m" % (np.unique(df_skater_stats_fp_sort['cluster_num'].values)[i])

        df_skater_tier = df_skater_stats_fp_sort[df_skater_stats_fp_sort["cluster_num"] == np.unique(df_skater_stats_fp_sort['cluster_num'].values)[i]]
        for j in range(len(df_skater_tier)):
            tier_table.add_row([df_skater_tier["skaterFullName"].values[j], np.round(df_skater_tier[stat_for_tiering].values[j], 2)])

        print(tier_table)

    return df_skater_stats_fp_sort


if __name__ == "__main__":

    positions = [item.strip() for item in sys.argv[17].split(",") if item.strip()]

    skater_single_season_tiers(
        sys.argv[1],
        float(sys.argv[2]),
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
        sys.argv[16],
        positions,
        )
