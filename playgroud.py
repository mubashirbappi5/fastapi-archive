import os

from dotenv import load_dotenv
from sqlalchemy import Boolean, Integer, String, column, create_engine, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
load_dotenv()
from sqlalchemy.orm import DeclarativeBase

from sqlalchemy.orm import DeclarativeBase



DbUrl = os.getenv("DATABASE_URL")


engine = create_engine(DbUrl)

with engine.connect() as conn:
    version= conn.execute(text("SELECT version()")).scalar()
    print(f"connected to {version.split(",")[0]}")

class Base(DeclarativeBase):
    pass

class CustomerDB(Base):
    __tablename__ = "customerdb"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    name: Mapped[str] = mapped_column(String(59), nullable=False)

    email: Mapped[str] = mapped_column(
        String(150), unique=True, nullable=False, index=True
    )

    phone: Mapped[str] = mapped_column(String(20), nullable=False)

    age: Mapped[int] = mapped_column(Integer, nullable=False)

    city: Mapped[str] = mapped_column(String(100), nullable=False)

    country: Mapped[str] = mapped_column(String(100), nullable=False)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


Base.metadata.create_all(bind=engine)
print("Table is ready..")    
    

SessionLocal = sessionmaker(bind=engine,autoflush=False,autocommit=False)



db = SessionLocal()

 # create a item
custo= CustomerDB(
    id = 1,
    name = "John Doe",
    email = "john@example.com",
    phone = "+8801712345678",
    age = 25,
    city = "Dhaka",
    country = "Bangladesh",
    is_active = True,
)

if db.get(CustomerDB,"1") is None:
    db.add(custo)
    db.commit()

  


# read this item
for i in db.query(CustomerDB).all():
    print(i.id,i.name,i.age,i.email)



# Update  
John_Doe = db.get(CustomerDB,"1")
John_Doe.age =56

db.commit()


# make a table  


