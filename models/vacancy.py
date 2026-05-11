from pydantic import BaseModel

class Vacancy(BaseModel):
    title: str
    company: str
    location: str
    link: str
    description: str = ""
    seniority_level: str = ""