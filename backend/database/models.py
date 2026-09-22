from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from backend.database.database import Base


class Repository(Base):
    __tablename__ = "repositories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    owner = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    stars = Column(Integer, default=0)
    forks = Column(Integer, default=0)
    open_issues = Column(Integer, default=0)

    language = Column(String(100), nullable=True)
    license = Column(String(255), nullable=True)

    created_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, nullable=True)

    default_branch = Column(String(255), nullable=True)

    analysis_results = relationship(
        "AnalysisResult",
        back_populates="repository",
        cascade="all, delete-orphan"
    )


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True)

    repository_id = Column(
        Integer,
        ForeignKey("repositories.id"),
        nullable=False
    )

    activity_score = Column(Integer, default=0)
    maintenance_score = Column(Integer, default=0)
    documentation_score = Column(Integer, default=0)
    community_score = Column(Integer, default=0)
    collaboration_score = Column(Integer, default=0)
    testing_score = Column(Integer, default=0)
    security_score = Column(Integer, default=0)

    overall_score = Column(Integer, default=0)

    recommendations = Column(Text, nullable=True)

    repository = relationship(
        "Repository",
        back_populates="analysis_results"
    )