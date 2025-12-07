from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship

from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, index=True, nullable=False)
    monthly_income = Column(Float, nullable=False)
    credit_score = Column(Integer, nullable=False)
    employment_status = Column(String, nullable=False)
    age = Column(Integer, nullable=False)

    matches = relationship("Match", back_populates="user")

class LoanProduct(Base):
    __tablename__ = "loan_products"

    id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String, nullable=False)
    provider_name = Column(String, nullable=False)
    interest_rate = Column(Float, nullable=False)
    min_monthly_income = Column(Float, nullable=False)
    min_credit_score = Column(Integer, nullable=False)
    min_age = Column(Integer, nullable=True)
    max_age = Column(Integer, nullable=True)

    matches = relationship("Match", back_populates="loan_product")

class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True)
    user_id_fk = Column(Integer, ForeignKey("users.id"), nullable=False)
    loan_product_id_fk = Column(Integer, ForeignKey("loan_products.id"), nullable=False)
    match_score = Column(Float, nullable=False, default=0.0)

    user = relationship("User", back_populates="matches")
    loan_product = relationship("LoanProduct", back_populates="matches")
