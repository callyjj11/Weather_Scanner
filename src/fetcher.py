import requests
from models import SingleDayTemp
from datetime import date,datetime 
from zoneinfo import ZoneInfo
from utils import print_table
from time import time

#! Note I use colour comments, #? is blue and represents thoughts/ questions I have for you.
'''
Quick plan, functions are Queary_site and format_data. DO not save the data yet.

TODO:
    - Get more weather parameters
    - Grab hourly data instead of daily, would be interesting to see stuff like average temp and when the peak weather is. 
'''


base_url = "https://api.open-meteo.com/v1/forecast"
base_params = {
    "latitude":-33.967,
    "longitude":151.088,#Penshurst, ideally
    "daily":"temperature_2m_max,temperature_2m_min",
    "timezone":"Australia/Sydney",
    "forecast_days":16,
    "past_days" : 3#reliability against post time changes
}
Sydney_TZ = ZoneInfo("Australia/Sydney")



def queary_site():
    """
    Sends request and returns raw json output. 

    Ok so all the extra logic is gone, this is purely the simplist possible function that asks for all available data
    """
  
    resp = requests.get(url= base_url, params=base_params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    # print(dict(resp.headers))
    print(resp.headers.get('X-RateLimit-Remaining'))
    # print(data)

    return data["daily"]



def format_data(data:dict)-> list[SingleDayTemp]:
    '''
    Takes the data dict from queary and returns a list of basemodels in order to easily save
    '''
    #~ Extract lists
    time_list = data['time']
    tmp_max = data['temperature_2m_max']
    tmp_min = data['temperature_2m_min']
    res = []
    current_time = datetime.now(Sydney_TZ)

    for day,tmin,tmax in zip(time_list,tmp_min,tmp_max,strict=True):
        lol = SingleDayTemp(
            time=day,
            temperature_2m_min= tmin,
            temperature_2m_max= tmax,
            fetched_at=current_time
        )
        res.append(lol)

    return res




if __name__ == "__main__":
    init = time()
    lol = queary_site()
    lol2 = format_data(lol)
    print_table(lol2)
    end = time()
    print(f"Fetching and formatting the data took {end-init:.2f} seconds")




    




