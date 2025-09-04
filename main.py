import pickle
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from typing import Annotated
from pydantic import BaseModel, Field, computed_field
import numpy as np
import pandas as pd
from send_sms import send_bulk_sms

with open('model.pkl', 'rb') as f:
    model = pickle.load(f)


app = FastAPI()

# List of target phone numbers

target_numbers = [
    '+9779840267935',
]

def format_alert_message(risk_level: int) -> str:
    levels = {
        1: 'Caution: Landslide risk detected. Please stay alert.',
        2: 'Warning: Increased risk of landslide. Make necessary preparations.',
        3: 'Emergency Alert: Extreme landslide risk. Move to a safe location if needed!'
    }
    return levels.get(risk_level, "Unknown risk level")


# pydantic Model for validating the incoming data
class LandslideRecord(BaseModel):
    Rainfall: Annotated[
        float,
        Field(..., description="Rainfall measured by rain gauge in mm")
    ]
    Water_level: Annotated[
        float,
        Field(..., description="Water level from ground or surface of water in meters")
    ]
    Inc30mup: Annotated[
        float,
        Field(..., description="Inclination 30 meters upslope")
    ]
    Inc30mdown: Annotated[
        float,
        Field(..., description="Inclination 30 meters downslope")
    ]
    Inc20mup: Annotated[
        float,
        Field(..., description="Inclination 20 meters upslope")
    ]
    Inc20mdown: Annotated[
        float,
        Field(..., description="Inclination 20 meters downslope")
    ]
    Inc10mup: Annotated[
        float,
        Field(..., description="Inclination 10 meters upslope")
    ]
    Inc10mdown: Annotated[
        float,
        Field(..., description="Inclination 10 meters downslope")
    ]
    tensiometer_1st: Annotated[
        float,
        Field(..., description="Soil suction reading from 1st tensiometer (kPa)")
    ]
    tensiometer_2nd: Annotated[
        float,
        Field(..., description="Soil suction reading from 2nd tensiometer (kPa)")
    ]
    tensiometer_3rd: Annotated[
        float,
        Field(..., description="Soil suction reading from 3rd tensiometer (kPa)")
    ]
    tensiometer_4th: Annotated[
        float,
        Field(..., description="Soil suction reading from 4th tensiometer (kPa)")
    ]
    tensiometer_5th: Annotated[
        float,
        Field(..., description="Soil suction reading from 5th tensiometer (kPa)")
    ]

    @computed_field(return_type=float, description="Average suction from five tensiometers")
    @property
    def avg_suction(self) -> float:
        avg_suction = np.mean([
            self.tensiometer_1st,
            self.tensiometer_2nd,
            self.tensiometer_3rd,
            self.tensiometer_4th,
            self.tensiometer_5th
        ])
        return avg_suction


@app.post('/predict')
def predict_landslide(data: LandslideRecord):

    df = pd.DataFrame([{
        'Rainfall': data.Rainfall,
        'Water_level': data.Water_level,
        'Inc30mup': data.Inc30mup,
        'Inc30mdown': data.Inc30mdown,
        'Inc20mup': data.Inc20mup,
        'Inc20mdown': data.Inc20mdown,
        'Inc10mup': data.Inc10mup,
        'Inc10mdown': data.Inc10mdown,
        'tensiometer_1st': data.tensiometer_1st,
        'tensiometer_2nd': data.tensiometer_2nd,
        'tensiometer_3rd': data.tensiometer_3rd,
        'tensiometer_4th': data.tensiometer_4th,
        'tensiometer_5th': data.tensiometer_5th,
        'avg_suction' : data.avg_suction
    }])

    prediction = model.predict(df)[0]
    
    if isinstance(prediction, (np.integer, np.int64)):
        prediction = int(prediction)
    elif isinstance(prediction, (np.floating, np.float64)):
        prediction = float(prediction)
        # Send alert if risk level is 2 or 3
    if prediction in [2, 3]:
        alert_message = format_alert_message(prediction)
        send_bulk_sms(target_numbers, alert_message)
    return JSONResponse(status_code=200, content={
        'predicted_risk_level': prediction
    })