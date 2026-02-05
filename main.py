from typing import Optional
from fastapi import Query
from fastapi import FastAPI ,HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel,computed_field,Field
from typing import Annotated,Literal 

import uvicorn
import json


app = FastAPI()

def load_data():
    with open("patients.json","r") as f:
        patients = json.load(f)
        return patients

def save_data(data):
    with open("patients.json","w") as f:
        json.dump(data,f,indent=4)

class Patient(BaseModel):
    id :Annotated[str,Field(...,description="ID of the patient ",example="P001")]
    name: Annotated[str,Field(...,description="Name of the patient ")]
    age: Annotated[int,Field(...,gt=0,lt=120,description="Age of the patient ",example=28)]
    city: Annotated[str,Field(...,description="City of the patient ",example="Guwahati")]
    gender: Annotated[Literal['male','female','other'],Field(...,description="Gender of the patient ",example="female")]
    height: Annotated[float,Field(...,gt=0,description="Height of the patient in mtrs ",example=1.65)]
    weight: Annotated[float,Field(...,gt=0,lt=300,description="Weight of the patient in kgs ",example=90.0)]
    @computed_field
    @property
    def bmi(self)->float:
        bmi=self.weight / (self.height * self.height**2)
        return round(bmi,2)
    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi < 18.5:
            return "Underweight"
        elif self.bmi < 25:
            return "Normal"
        elif self.bmi < 30:
            return "Overweight"
        else:
            return "Obese"

class PatientUpdate(BaseModel):
    name : Annotated[Optional[str],Field(default=None, description="Name of the patient ")]
    city : Annotated[Optional[str],Field(default=None, description="City of the patient ")]
    age : Annotated[Optional[int],Field(default=None, gt=0,lt=120,description="Age of the patient ")]
    gender : Annotated[Optional[Literal['male','female','other']],Field(default=None, description="Gender of the patient ")]
    height : Annotated[Optional[float],Field(default=None, gt=0,description="Height of the patient in mtrs ")]
    weight : Annotated[Optional[float],Field(default=None, gt=0,lt=300,description="Weight of the patient in kgs ")]

@app.get("/")
def read_root():
    return {"message": "Hello World"}

@app.get("/about")
def about():
    return {"message": "About Page"}

@app.get("/view/{id}")
def view(id):
    with open("patients.json","r") as f:
        patients = json.load(f)
        if id not in patients.keys():
            raise HTTPException(status_code=404,detail="Patient not found")
        else :
            return patients[id]



@app.get("/sort")
def sort_patients(sort_by: str = Query(...,description="Sort by height or weight or  bmi "),order_by : str = Query("asc",description="Ascending or Descending")):
    valid_feilds =['height','weight','bmi']
    if sort_by not in valid_feilds:
        raise HTTPException(status_code=400,detail="Invalid sort field")
    if order_by not in ["asc","desc"]:
        raise HTTPException(status_code=400,detail="Invalid order by")
    with open("patients.json","r") as f:
        patients = json.load(f)      
    sorted_patients = sorted(patients.items(),key=lambda x:x[1][sort_by],reverse=order_by=="desc")
    return dict(sorted_patients)      

@app.post('/create') 
def create_patient(patient:Patient):
    data = load_data()

    if patient.id in data:
        raise HTTPException(status_code=400,detail="Patient already exists")
    data[patient.id] = patient.model_dump(exclude=['id'])
    save_data(data)
    return JSONResponse(content=patient.model_dump(exclude=['id']),status_code=201) 

@app.put('/update/{id}')
def update_patient(id:str,patient:PatientUpdate):
    data = load_data()
    if id not in data:
        raise HTTPException(status_code=404,detail="Patient not found")
    
    existing_patient_info = data[id]
    update_patient_info = patient.model_dump(exclude_unset=True)
    for key, value in update_patient_info.items():
        existing_patient_info[key] = value
    
    existing_patient_info['id']=id
    patient_pydentic_obj = Patient(**existing_patient_info)
    existing_patient_info = patient_pydentic_obj.model_dump(exclude='id')
    data[id] = existing_patient_info
    save_data(data)
    return JSONResponse(content={"message":"Patient updated successfully"},status_code=200)  

@app.delete('/delete/{id}')
def delete_patient(id:str):
    data = load_data()
    if id not in data:
        raise HTTPException(status_code=404,detail="Patient not found")
    del data[id]
    save_data(data)
    return JSONResponse(content={"message":"Patient deleted successfully"},status_code=200)  

