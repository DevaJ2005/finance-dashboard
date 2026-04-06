from sqlmodel import create_engine, Session, SQLModel

db_file = "finance_records.db"
sqlite_url = f"sqlite:///{db_file}"
engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})

def create_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
