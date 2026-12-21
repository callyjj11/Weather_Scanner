import requests
from pydantic import BaseModel, Field, ValidationError, model_validator
from datetime import date,datetime 

from copy import copy
from warnings import warn

#! Note I use colour comments, #? is blue and represents thoughts/ questions I have for you.
'''
Quick plan, functions are Queary_site and format_data. DO not save the data yet.

TODO:
    - Get more weather parameters
    - Grab hourly data instead of daily, would be interesting to see stuff like average temp and when the peak weather is. How does hourly work for past_days?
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



def queary_site(target_date: date|None = None):
    """
    Sends request and returns raw json output. 

    Ok so by default this will query all 16 possible days into the future that 
    the API allows. I've added the ability to choose a target date and only 
    look forward till that point, not shure why I would ever use this but it 
    was part of the initial architecture, idk.
    """
    used_params = copy(base_params)
    if target_date is not None:
        now:date = datetime.now().date() #?Is this correct, without the typehint, now was classed as a _Date. Which is strange, hope it cases
        #? Btw about the timezone thing, can you guide me step by step how to fix it here?
        time_left = target_date-now#? So its still a time delta even when using dates and not deatetimes?
        days_left = time_left.days 
        if days_left<0:
            raise ValueError("Target date cannot be in the past") 
        #How is the upper helper supposed to differentiate between caller bug and runtime errors? Also which of the two does this fall under, my idea for the archtecture was that you give the server a date then is will keep querieing to that date till the day comes, after that I suppose it should crash but letting it happen this way feels inelegant (not that I care I guess) but it would be preferable if instead there was a notification on the dashboard that was like here your experiment is over and all the data has been collected! here is the way the tempretures for that day changed over time. By that logic, ideally the program shouldnt crash until the target day is yesturday so that way you have the true temps to compare against
        elif days_left<16:
            used_params["forecast_days"] = days_left
        else: #~ Should only happen if days are greater than 16
            warn("Target date is too far in future, defaults to maximum future read",UserWarning)

    resp = requests.get(url= base_url, params=used_params, timeout=2)
    data = resp.json()

    # print(data)

    return data["daily"]

class SingleDayTemp(BaseModel):
    """
    A validator for a single date worth of weather data.

    Will grow exponentially larger as more data is saved to sql, leaving it as 
    future work for now.
    """
    time:str = Field(max_length=10, min_length=10)#? Ok saw that comment, I guess I tried the exact same thing in a stupid way, should I still change it to natively adsk for date?
    temperature_2m_min:float = Field(le=60,ge=-30)
    temperature_2m_max:float = Field(le=60,ge=-30)
    requested_time = datetime.now()#? Obviously I also need to save the time the request happened in SQL, I think that more precision is better in this case as it might be benificial to take multiple quearies a day.


    @model_validator(mode="after")
    def validate_data(self):
        self.date = date.fromisoformat(self.time)#? Confirm that this will work, furthermore should I not be saving the date in this format, since it needs to be saved in sql?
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

    for day,tmin,tmax in zip(time_list,tmp_min,tmp_max,strict=True):
        lol = SingleDayTemp(
            time=day,
            temperature_2m_min= tmin,
            temperature_2m_max= tmax
        )
        res.append(lol)

    return res




if __name__ == "__main__":
    lol = queary_site()
    lol2 = format_data(lol)
    print(lol2)




    




