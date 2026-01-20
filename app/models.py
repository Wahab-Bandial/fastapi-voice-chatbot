from sqlalchemy import Column, String, Integer, Text
from .database import Base

class CompanyPrompt(Base):
    __tablename__ = "company_prompts"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(String, unique=True, index=True)
    prompt = Column(Text)
    image_path = Column(String, nullable=True)
