import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db import engine, Base
from app.models import Job

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created in PostgreSQL!")
