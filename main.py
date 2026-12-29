# part 1 :  load databace url form .env
from sqlite3 import IntegrityError

from fastapi import HTTPException, Query

from dotenv  import load_dotenv
from sqlalchemy import Column, Integer, String, create_engine, func, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker
load_dotenv()
import os 

DbUrl =os.getenv("DATABASE_URL") 


#part 2 create a engine 

engine = create_engine(DbUrl)

with engine.connect() as conn:
    version= conn.execute(text("SELECT version()")).scalar()
    print(f"connected to {version.split(",")[0]}")


# part -3     
sessionLocal = sessionmaker(bind=engine,autoflush=False,autocommit=False)


class Base(DeclarativeBase):
    pass


#part -4 crate table 

class StudentDB(Base):
    __tablename__ = "student_records"
    id      = Column(String, primary_key=True)
    name    = Column(String(50), nullable=False)
    age     = Column(Integer, nullable=False)
    course  = Column(String(50), nullable=False)
    marks   = Column(Integer, nullable=False)
    email   = Column(String, unique=True, nullable=False)  


#bind=engine -> every session travels to this road
Base.metadata.create_all(bind=engine)
print("Table ready...")


# par 6 pydentic schemas for input (student input , student update)

from pydantic import BaseModel, ConfigDict, EmailStr, Field, computed_field, field_validator

class StudentCreate(BaseModel):
    id:str =Field(...,examples=['S001'])
    name:str = Field(...,min_length=2,max_length=50)
    age:int = Field(...,gt=0,le=100)
    email:EmailStr
    course:str = Field(...,max_length=50)
    marks:int = Field(...,ge=0,le=100)



    @field_validator("name")
    @classmethod
    def cheak_name(cls,value):
        if not value.replace(" ","").isalpha():
            raise ValueError("Name must contian only letter and space")
        return value.title()



class StudentUpdate(BaseModel):

    id: str | None = Field(default=None, examples=['S001'])
    name: str | None = Field(default=None, min_length=2, max_length=50)
    age: int | None = Field(default=None, gt=0, le=100)
    email: EmailStr | None = None
    course: str | None = Field(default=None, max_length=50)
    marks: int | None = Field(default=None, ge=0, le=100)


    @field_validator("name")
    @classmethod
    def cheak_name(cls,value):
        if not value.replace(" ","").isalpha():
            raise ValueError("Name must contian only letter and space")
        return value.title()


# part 6 pydentic schemas for output (studentresponce , studentpage,message)

class StudentResponse(StudentCreate):
    
    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def grade(self) -> str:
        if self.marks >= 90:
            return "A+"
        elif self.marks >= 80:
            return "A"
        elif self.marks >= 70:
            return "B"
        elif self.marks >= 60:
            return "C"
        elif self.marks >= 50:
            return "D"
        else:
            return "F"


class StudentPage(BaseModel):
    total: int
    students: list[StudentResponse]


class Message(BaseModel):
    message: str



#part 7 get_db()


def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()    



# part 8 : create fast api app 

from fastapi import Depends, FastAPI, Path
from sqlalchemy.orm import Session
app = FastAPI()

@app.get("/")
def home():
    return {"message":"our fast api"}



#part 9 get first student  
@app.get("/student/{student_id}",response_model=StudentResponse)
def get_student(
    student_id:str = Path(...,description="the id of the student"),
    db : Session = Depends(get_db)
):
    student = db.get(StudentDB,student_id)
    if student is None:
        raise HTTPException(status_code=404, detail=f"student with the id '{student_id}' not found")
    return student



# part 10 post - make a student 
@app.post('/createStudent',response_model=StudentResponse,status_code=201)
def create_student(student:StudentCreate,
                   db:Session=Depends(get_db)
                   ):
    if db.get(StudentDB,student.id):
        raise HTTPException(status_code=400, detail=f"studnet with id already exists")

    new_student = StudentDB(**student.model_dump())


    db.add(new_student)
    try:
      
      db.commit()

    except IntegrityError:
        raise HTTPException(status_code=400,detail=f"Email '{student.email}' is already used by anotehr student")  
    db.refresh(new_student)
    return new_student



#part 11 put update a studnet


@app.put("/updatestudent/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: str,
    student_data: StudentUpdate,
    db: Session = Depends(get_db)
):
    # Find student from database
    db_student = db.get(StudentDB, student_id)

    if db_student is None:
        raise HTTPException(
            status_code=404,
            detail=f"Student {student_id} not found"
        )

    # Extract only provided fields
    changes = student_data.model_dump(exclude_unset=True)

    # Update student
    for key, value in changes.items():
        setattr(db_student, key, value)

    try:
        db.commit()
        db.refresh(db_student)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    return db_student



# part 12 : delete - remvoe a student  

@app.delete("/deletestudent/{student_id}")
def delete_student(student_id:str=Path(...,description="this is student id"),db: Session = Depends(get_db)):
    student = db.get(StudentDB,student_id)
    if student is None:
        raise HTTPException(status_code=404,detail="studnet not found")
    db.delete(student)
    db.commit()
    return{"message":f"student {student_id} deleted successfully "}




#part 13 get all student ( filter sort paginate )

Sort_field = ["marks","age","name"]
sort_order =["asc","desc"]

@app.get("/students",tags=["GET ROUTE"])
def get_all(
    course:str | None=Query(None,description="show only students in this course",example=["Python"]),
    sort_by:str | None = Query(None,description="sort by marks , age , name"),
    order:str= Query("asc",description="asc or desc" ,example=["asc"]),
    page: int = Query(
    default=1,
    ge=1,
    description="Page number"),
    limit: int = Query(
    default=10,
    ge=1,
    le=100,
    description="Number of students per page"),
    db:Session=Depends(get_db)

):
    if sort_by is not None and sort_by not in Sort_field:
        raise HTTPException(status_code=400,detail=f"Invaild sortby '{sort_by}' Choose from '{Sort_field}'") 
    if order not in sort_order:
        raise HTTPException(status_code=400,detail=f"Invaild order'{order}',choose from {sort_order}")
    query = db.query(StudentDB)

    if course:             
        query = query.filter(func.lower(StudentDB.course) == course.lower())

    total_students = query.count()

    if sort_by:
        column = getattr(StudentDB, sort_by)   

        if order == "desc":
            query = query.order_by(column.desc())
        else:
            query = query.order_by(column.asc())

    else:
        query = query.order_by(StudentDB.id)    #Fixed Order, so pages never repeat a student

    start = (page-1) * limit #page=2,limit=2 -> start = 2
    students = query.offset(start).limit(limit).all()

    return {
        "page" : page,
        "limit" : limit,
        "total_students": total_students,
        "students" : students
    }

