from sqlalchemy import Column, Integer, String, Date
from .database import Base


class Internship(Base):
    __tablename__ = "internships"

    id = Column(Integer, primary_key=True, index=True)
    studentName = Column(String, nullable=False)
    companyName = Column(String, nullable=False)
    internshipTitle = Column(String, nullable=False)
    startDate = Column(Date, nullable=False)
    endDate = Column(Date, nullable=False)