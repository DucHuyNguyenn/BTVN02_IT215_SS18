from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from . import services, schemas

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Course Students API",
    description="Lấy danh sách sinh viên của một khóa học",
    version="1.0.0",
)


@app.get("/courses/{course_id}/students", response_model=schemas.CourseStudentsResponse)
def get_course_students(course_id: int, db: Session = Depends(get_db)):
    course, students = services.get_students_of_course(db, course_id)
    return schemas.CourseStudentsResponse(
        course_id=course.id,
        course_name=course.name,
        total_students=len(students),
        students=students,
    )


@app.get("/")
def root():
    return {"message": "Course Students API is running."}
