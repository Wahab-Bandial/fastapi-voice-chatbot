from .models import CompanyPrompt
from .database import SessionLocal
from sqlalchemy.orm import Session

def get_company_data(db: Session, company_id: str):
    return db.query(CompanyPrompt).filter(CompanyPrompt.company_id == company_id).first()
