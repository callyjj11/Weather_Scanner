from pydantic import BaseModel, Field, ValidationError, model_validator
from datetime import date,datetime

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