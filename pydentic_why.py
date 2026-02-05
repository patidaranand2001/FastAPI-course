from pydantic import BaseModel
import json

class Patient(BaseModel):
    name: str
    age: int
    gender: str
    height: float
    weight: float
    bmi: float
    verdict: str

def insert_patient(patient:Patient):
    with open("patients.json","r") as f:
        patients = json.load(f)
        patients[patient.name] = patient
        # print(f"patients is {patients}")
        print(f"patient is {patient}")
    with open("patients.json","w") as f:
        json.dump(patients,f,indent=4)
    return patient


p=insert_patient(Patient(name="Ananya Verma",age=28,gender="female",height=1.65,weight=90.0,bmi=33.06,verdict="Obese"))   
print(p)