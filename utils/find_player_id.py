"""
Look up an NHL player's numeric ID by full name and season.

Uses ``nhlpy.nhl_client.NHLClient`` to scan current NHL team rosters across
forwards, defensemen, and goalies for an exact ``"<firstName> <lastName>"``
match.

Arguments:
    player_name (str): Full player name passed via ``sys.argv[1]`` (for
        example, ``"Connor McDavid"``).
    season (str): Eight-digit season string passed via ``sys.argv[2]`` (for
        example, ``"20252026"``).

Ways to run script:
    Command-line usage:
        python find_player_id.py "<player_name>" "<season>"

    Use bash script submit_scripts/run_find_player_id.sh
        ./run_find_player_id.sh (modify input variables)
"""

import numpy as np
import pandas as pd
import sys

from nhlpy.nhl_client import NHLClient

def find_player_id(player_name, season):

    """Look up an NHL player's numeric ID by full name.

    Queries all current NHL teams through ``NHLClient`` and scans each team's
    roster across all position groups (forwards, defensemen, and goalies) for
    an exact match on ``"<firstName> <lastName>"``.

    Parameters
    ----------
    player_name : str
        Full name of the player to match against each roster entry's default
        first and last name (case-sensitive, separated by a single space).
    season : str
        Season identifier passed to the function (for example, ``"20252026"``).

    Returns
    -------
    int
        The NHL player ID of the last matching player found across team
        rosters.

    Raises
    ------
    UnboundLocalError
        If no player on any scanned roster matches ``player_name``.
    """

    client = NHLClient(debug=False)

    # find player and get player_id
    get_player = player_name
    #position = "forwards" # dict_keys(['forwards', 'defensemen', 'goalies'])

    # Get all current teams
    teams = client.teams.teams()
    for team in teams:

        roster = client.teams.team_roster(team_abbr=team["abbr"], season=season)
        for position in roster:
            for player in roster[position]:
                if player["firstName"]["default"] + " " + player["lastName"]["default"] == get_player:
                    player_id = player["id"]

    return player_id


if __name__ == "__main__":

    print(sys.argv[1])
    player_id = find_player_id(sys.argv[1], sys.argv[2])
    print(player_id)
