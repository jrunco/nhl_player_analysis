import numpy as np
import pandas as pd
import sys

from nhlpy.nhl_client import NHLClient
from nhlpy.api.query.builder import QueryBuilder, QueryContext
from nhlpy.api.query.filters.season import SeasonQuery
from nhlpy.api.query.filters.game_type import GameTypeQuery


def query_skater_stats(season_start, season_end, report_type, limit: int = 100):

    """
    Fetch aggregated regular-season skater statistics across paginated API results.

    Builds a query filtered to regular-season games (``game_type="2"``) across the
    given season span and requests batches from
    ``NHLClient.stats.skater_stats_with_query_context`` with ``aggregate=True``
    until all matching records reported by ``response['total']`` are collected.

    Parameters
    ----------
        season_start: Starting season passed to ``SeasonQuery``.
        season_end: Ending season passed to ``SeasonQuery``.
        report_type: Skater stats report name passed to
            ``skater_stats_with_query_context``. Here are all report_type
            options:
                    "summary"
                    "bios"
                    "faceoffpercentages"
                    "faceoffwins"
                    "goalsForAgainst"
                    "realtime"
                    "penalties"
                    "penaltykill"
                    "penaltyShots"
                    "powerplay"
                    "puckPossessions"
                    "summaryshooting"
                    "percentages"
                    "scoringRates"
                    "scoringpergame"
                    "shootout"
                    "shottype"
                    "timeonice"
        limit (int, optional): Maximum number of records to fetch per API
            request. Defaults to 100.


    Returns
    -------
        list: Combined skater stat records collected from ``response['data']``
        across all pages.
    """

    filters = [
    SeasonQuery(season_start=season_start, season_end=season_end),
    GameTypeQuery(game_type="2"),
    #OpponentQuery(opponent_franchise_id="2"),
    ]
    context: QueryContext = QueryBuilder().build(filters=filters)
    all_data = []
    start = 0

    client = NHLClient(debug=False)

    while True:
        response = client.stats.skater_stats_with_query_context(
            report_type=report_type,
            query_context=context,
            aggregate=True,
            limit=limit,
            start=start
        )

        total = response['total']
        batch_data = response['data']
        all_data.extend(batch_data)

        if len(all_data) >= total:
            break

        start += limit

    ''' will making this a df and returning a df ruin other code??? '''
    #df_all_data = all_data

    return all_data


if __name__ == "__main__":

    skater_stats = query_skater_stats(sys.argv[1], sys.argv[2], sys.argv[3])#, sys.argv[4])
    print(pd.DataFrame(skater_stats))
