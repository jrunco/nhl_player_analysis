#!/bin/bash

PLAYER_ID="8475726"
PATH_TO_TEAM_IMAGES="../nhl_team_logos"
python ../get_skater_stats_by_season.py "$PLAYER_ID" "$PATH_TO_TEAM_IMAGES"

echo "script complete"
