from pydantic import BaseModel, EmailStr

class CSVUploadResponse(BaseModel):
    rows_inserted: int
    n8n_trigger_status: str

    class Config:
        orm_mode = True

class UserBase(BaseModel):
    user_id: str
    email: EmailStr
    monthly_income: float
    credit_score: int
    employment_status: str
    age: int

class User(UserBase):
    id: int

    class Config:
        orm_mode = True
