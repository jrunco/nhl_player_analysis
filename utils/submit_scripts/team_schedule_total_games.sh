#!/bin/bash

START_DATE="2026-09-29"
END_DATE="2027-04-04"

python ../team_schedule_total_games.py "$START_DATE" "$END_DATE"

echo "script complete"
