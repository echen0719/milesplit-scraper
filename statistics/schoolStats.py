import os
import sys
import random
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

def getTotalAthletes(results):
    return len(set(row[0] for row in results)) # counts number of athlete IDs

def analyzeMeets(results):
    meets = {}

    for athleteID, gender, meetID, meetName, event, units in results:
        if units is None or gender not in ("M", "F"):
            continue

        if meetID not in meets: # each meet gets it own entry
            meets[meetID] = {"name": meetName, "events": {}}

        if event not in meets[meetID]["events"]: # athletes split by gender
            meets[meetID]["events"][event] = {"M": [], "F": []}

        seconds = float(units) / 1000
        meets[meetID]["events"][event][gender].append(seconds)

    for meetID, meetData in meets.items():
        print("\nMeet: {} ({})\n\n".format(meetData["name"], meetID))

        for event, genders in sorted(meetData["events"].items()):
            print("\n{}".format(event))

            boys = genders["M"]
            girls = genders["F"]

            print("\t\nBoys average is about {:.2f} with {} performances".format(np.mean(boys), len(boys)))
            print("\nSample of 15 results: {}".format(random.sample(boys, min(15, len(boys))))) # some meets are small

            print("\t\nGirls average is about {:.2f} with {} performances".format(np.mean(girls), len(girls)))
            print("\nSample of 15 results: {}".format(random.sample(girls, min(15, len(girls)))))

def main():
    query = "SELECT {}, {}, {}, {}, {}, {} FROM {} WHERE {} = ?".format(
        columns["ATHLETE_ID"],
        columns["GENDER"],
        columns["MEET_ID"],
        columns["MEET_NAME"],
        columns["EVENT_CODE"],
        columns["EVENT_UNITS"],
        tableName,
        columns["SCHOOL_ID"]
    )

    results = con.execute(query, ["3965"]).fetchall()

    print("Total unique athletes: {}".format(getTotalAthletes(results)))
    analyzeMeets(results)

if __name__ == "__main__":
    main()