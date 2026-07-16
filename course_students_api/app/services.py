"""
Lấy danh sách sinh viên (ACTIVE) đã đăng ký (STUDYING hoặc COMPLETED) một khóa học.

Giải pháp được chọn: dùng JOIN giữa Student và Enrollment, lọc và sắp xếp
ngay trong 1 câu truy vấn, thay vì query Enrollment rồi lặp qua từng dòng
để query Student riêng lẻ (N+1 query).
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from .models import Student, Course, Enrollment, StudentStatus, EnrollmentStatus


def get_course_or_404(db: Session, course_id: int) -> Course:
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy khóa học với id={course_id}.",
        )
    return course


def get_students_of_course(db: Session, course_id: int):
    # 1. Kiểm tra khóa học tồn tại trước tiên.
    course = get_course_or_404(db, course_id)

    # 2. Một câu truy vấn JOIN duy nhất:
    #    - Lọc Enrollment: course_id đúng, status IN (STUDYING, COMPLETED)
    #    - Lọc Student: status = ACTIVE
    #    - distinct(): loại bỏ sinh viên trùng (nếu có nhiều bản ghi enrollment)
    #    - order_by(full_name asc): sắp xếp theo tên tăng dần
    students = (
        db.query(Student)
        .join(Enrollment, Enrollment.student_id == Student.id)
        .filter(
            Enrollment.course_id == course_id,
            Enrollment.status.in_(
                [EnrollmentStatus.STUDYING, EnrollmentStatus.COMPLETED]
            ),
            Student.status == StudentStatus.ACTIVE,
        )
        .distinct()
        .order_by(Student.full_name.asc())
        .all()
    )

    return course, students
