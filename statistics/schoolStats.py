import os
import sys
import duckdb
import numpy as np
import heapq

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from schema import columns, tableName

# old stuff I don't wanna type out again...
from percentiles import *

if len(sys.argv) < 2:
    print("Usage: python {} <database.duckdb>".format(sys.argv[0]))
    exit()

dbFile = sys.argv[1]
con = duckdb.connect(dbFile)

def getTotalAthletes():
    return len(set(row[0] for row in results)) # counts number of athlete IDs

def analyzeMeets(results):
    meets = {}

    for athleteID, gender, meetID, meetName, event, units in results:
        if units is None or gender not in ("M", "F"):
            continue

        if meetID not in meets: # each meet gets it own entry
            meets[meetID] = {"name": meetName, "events": {}}

        # should print something like:
        #
        # meetID
        #     name
        #     events
        #         1600m
        #             M: (name, id, time)
        #             F: (name, id, time)
        #         3200m
        #             M: (name, id, time)
        #             F: (name, id, time)
        #         ...

def main():
    query = "SELECT {}, {},  {}, {}, {} FROM {} WHERE {} = ? {}".format(
        columns["ATHLETE_ID"],
        columns["GENDER"],
        columns["MEET_ID"],
        columns["MEET_NAME"],
        columns["EVENT_MARK"],
        columns["EVENT_UNITS"],
        tableName,
        columns["SCHOOL_ID"]
    )

    results = con.execute(query, ["3965"]).fetchall()

    print("Total unique athletes: {}".format(getTotalAthletes(results)))
    analyzeMeets(results)

if __name__ == "__main__":
    main()