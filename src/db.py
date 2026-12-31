#^ This is the module that creates and inserts info into the database, it is not the module that reads then formats information from the database using fast api

from pathlib import Path
import contextlib
import sqlite3
from models import SingleDayTemp
from warnings import warn
from datetime import datetime


#Ok full honesty, we didn't fully cover how to make databases so I am copying what you did a lot but I think thats fine cause in writing it out from scratch I'm still learning

default_path = Path(__file__).resolve().parent.parent /"data" / "weather.db"


def reset_database(db_path:Path = default_path):
    '''
    This eraises wipes then resets the database, should create it if it does not yet exist
    '''
    #^ I already made the data folder so I'm going to skip mkdir
    with contextlib.closing(sqlite3.connect(db_path)) as conn:
        cur = conn.cursor()
        cur.execute("DROP TABLE IF EXISTS weather;")#Remind me the point of a semicolon, I dont recall useing it
        cur.execute(
            '''
            CREATE TABLE weather (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target_date TEXT NOT NULL,
                fetched_at TEXT NOT NULL,
                fetched_bucket TEXT NOT NULL,
                temp_min REAL NOT NULL,
                temp_max REAL NOT NULL,
                is_truth INTEGER NOT NULL CHECK (is_truth IN (0,1))
            )
            '''
        )
        conn.commit()

def create_database(db_path:Path = default_path):
    db_path.parent.mkdir(exist_ok=True)#I'm not going to bother with parents=true because data in the workspace folder so the parent MUST exist
    with contextlib.closing(sqlite3.connect(db_path)) as conn:
            cur = conn.cursor()
            cur.execute(
                '''
                CREATE TABLE IF NOT EXISTS weather (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    target_date TEXT NOT NULL,
                    fetched_at TEXT NOT NULL,
                    fetched_bucket TEXT NOT NULL,
                    temp_min REAL NOT NULL,
                    temp_max REAL NOT NULL,
                    is_truth INTEGER NOT NULL CHECK (is_truth IN (0,1))
                )
                '''
            )
            conn.commit()

def convert_to_params(data_point: SingleDayTemp)-> tuple:
    '''
    Helper function to convert a my custom basemodel into a list of params that
    can be directly inserted into a row of the db
    '''
    target_date = data_point.time.isoformat()
    fetched_at = data_point.fetched_at.isoformat(timespec="seconds")
    fetched_bucket = data_point.fetched_at.strftime(r"%Y-%m-%dT%H")
    temp_min = data_point.temperature_2m_min
    temp_max = data_point.temperature_2m_max
    is_truth = 1 if data_point.time < data_point.fetched_at.date() else 0
    return(target_date,fetched_at,fetched_bucket,temp_min,temp_max,is_truth)

    

def insert_data(data:list[SingleDayTemp],db_path:Path = default_path):
    '''
    Takes all the data from a query, checks for duplication and inserts those not duplicated

    There HAS to be a better way to do this that I'm missing, ineffiency is fine for my case but please tell me what normal people do
    '''
    #^Just in case
    create_database(db_path)


    future_quearies = []
    future_ans = []
    past_quearies = []
    past_ans = []
    total_params = []

    #^ Determine is_truth
    for i in range(len(data)):
        data_point = data[i]
        params = convert_to_params(data_point)
        total_params.append(params)
        if params[-1]==1:
            past_quearies.append((i,params[0],params[1],params[3],params[4]))#target date, featched_at, temp_min, temp_max
        else:
            future_quearies.append((i,params[0],params[2]))#target date and params

    #^ Determine if entry is to be inserted, updated or skipped
    with contextlib.closing(sqlite3.connect(db_path)) as conn:
        cur = conn.cursor()
        for quear in future_quearies:
            lol = cur.execute(
                "SELECT fetched_bucket FROM weather WHERE target_date = ? AND is_truth = 0;",
                (quear[1],))
            lol2 = lol.fetchall()
            lol3 = [x[0] for x in lol2]
            if quear[2] in lol3: 
                future_ans.append((quear[0], "Skip"))#^ If the current featched_bucket is already filled, no point inserting the row. I'm going to ignore possibility of update for now
            else:
                future_ans.append((quear[0], "Insert"))

        for quear in past_quearies:
            lol = cur.execute(
                "SELECT temp_min, temp_max, fetched_at FROM weather WHERE target_date = ? AND is_truth = 1;",
                (quear[1],)
            )
            lol2 = lol.fetchall()
            if not lol2:
                past_ans.append((quear[0],"Insert"))#^ If there is no existing truth, add the whole row.
                continue
            if len(lol2)>1:
                raise RuntimeError("Somehow, there are multiple 'truths' for a single target date")            
            old_min, old_max, old_time = lol2[0]
            if (old_min,old_max)!= (quear[3],quear[4]) and datetime.fromisoformat(old_time)<datetime.fromisoformat(quear[2]):
                warn("It seems like the past is not immutable, what time traveller do I need to stop?")#We will go over how to convert this to a logger later idk
                past_ans.append((quear[0],"Update"))
            else:
                past_ans.append((quear[0], "Skip"))

    ans = past_ans+future_ans
    ans.sort()#~ Sort by index, now ans should line up well with param
    #^ Actually insert/ update the database
    with contextlib.closing(sqlite3.connect(db_path)) as conn:
        cur = conn.cursor()
        for i in range(len(total_params)):
            params = total_params[i]
            action = ans[i][1]
            if action == "Insert":
                cur.execute(
                    "INSERT INTO weather (target_date,fetched_at,fetched_bucket,temp_min,temp_max,is_truth) VALUES(?,?,?,?,?,?)",
                    params
                )
            elif action == "Update":
                cur.execute(
                    '''
                    UPDATE weather
                    SET temp_min = ?, temp_max = ?, fetched_bucket = ?, fetched_at = ?
                    WHERE target_date = ? AND is_truth = 1
                    ''',
                    (params[3],params[4],params[2],params[1],params[0])
                )
        conn.commit()

            


    


if __name__=="__main__":
    print(__file__,"lol")