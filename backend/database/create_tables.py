from backend.database.database import engine, Base
from backend.database.models import Repository, AnalysisResult


print("Creating database tables...")

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")