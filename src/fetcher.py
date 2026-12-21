import requests
from pydantic import BaseModel, Field, ValidationError, model_validator
from datetime import date,datetime 
from zoneinfo import ZoneInfo


#! Note I use colour comments, #? is blue and represents thoughts/ questions I have for you.
'''
Quick plan, functions are Queary_site and format_data. DO not save the data yet.

TODO:
    - Get more weather parameters
    - Grab hourly data instead of daily, would be interesting to see stuff like average temp and when the peak weather is. 
'''


base_url = "https://api.open-meteo.com/v1/forecast"
base_params = {
    "latitude":-33.87,
    "longitude":151.21,
    "daily":"temperature_2m_max,temperature_2m_min",
    "timezone":"Australia/Sydney",
    "forecast_days":16,
    "past_days" : 1
}
Sydney_TZ = ZoneInfo("Australia/Sydney")



def queary_site(target_date: date|None = None):
    """
    Sends request and returns raw json output. 

    Ok so all the extra logic is gone, this is purely the simplist possible function that asks for all available data
    """
  
    resp = requests.get(url= base_url, params=base_params, timeout=5)
    resp.raise_for_status()
    data = resp.json()

    # print(data)

    return data["daily"]

class SingleDayTemp(BaseModel):
    """
    A validator for a single date worth of weather data.

    Will grow exponentially larger as more data is saved to sql, leaving it as 
    future work for now.
    """
    time:date
    temperature_2m_min:float = Field(le=60,ge=-30)
    temperature_2m_max:float = Field(le=60,ge=-30)
    fetched_at: datetime

    @model_validator(mode="after")
    def validate_data(self):
        if self.temperature_2m_min> self.temperature_2m_max:
            raise ValueError(
                "Somehow the max tempreture today is cooler than the minium")

        return self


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
    lol = queary_site()
    lol2 = format_data(lol)
    print(lol2)




    




