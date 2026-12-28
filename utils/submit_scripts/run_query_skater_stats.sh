#!/bin/bash

START_SEASON="20262027"
END_SEASON="20262027"
REPORT_TYPE="summary"
#LIMIT="100"

python ../query_skater_stats.py "$START_SEASON" "$END_SEASON" "$REPORT_TYPE" #"$LIMIT"

echo "script complete"
