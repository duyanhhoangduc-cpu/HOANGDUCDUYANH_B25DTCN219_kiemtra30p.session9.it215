from datetime import datetime, timezone
from fastapi import FastAPI, Request, status, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI()

courses_db = [
    {"id": 1, "course_name": "FastAPI Masterclass", "duration_hours": 32, "price": 1500000, "status": "active", "created_at": "2026-07-01T02:00:00Z"},
    {"id": 2, "course_name": "NextJS Next-Level", "duration_hours": 45, "price": 1800000, "status": "active", "created_at": "2026-07-01T03:15:00Z"}
]

current_id_counter = 2

class CourseCreateSchema(BaseModel):
    Course_name : str = Field(...,min_length = 5)
    duration_hours : int = Field(...,gt=0)
    price : int = Field(...,ge=0)

def format_response(status_code: int, message: str, path: str, data: float = None, error: str = None):
    return {
        "statusCode": status_code,
        "message": message,
        "data": data,
        "error": error,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "path": path
    }

@app.add_exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=format_response(
            status_code=422,
            message="Lỗi: Dữ liệu nhập vào không hợp lệ hoặc thiếu trường bắt buộc!",
            path=request.url.path,
            error="ERR-VAL-01: Invalid input data format."
        )
    )

@app.get("/courses")
def get_all_courses(request: Request):
    return format_response(
        status_code=200,
        message="Lấy danh sách khóa học thành công!",
        path=request.url.path,
        data=courses_db
    )

@app.post("/courses")
def create_new_course(request: Request, payload: CourseCreateSchema):
    global current_id_counter
    
    for course in courses_db:
        if course["course_name"].lower() == payload.course_name.strip().lower():
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Lỗi: Tên khóa học này đã tồn tại trong danh mục đào tạo!",
                    "error": "ERR-EDU-01: Course name duplicates an existing record in memory array."
                }
            )
            
    current_id_counter += 1
    new_course = {
        "id": current_id_counter,
        "course_name": payload.course_name,
        "duration_hours": payload.duration_hours,
        "price": payload.price,
        "status": "active",
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    }
    courses_db.append(new_course)
    
    return format_response(
        status_code=201,
        message="Tạo mới khóa học thành công!",
        path=request.url.path,
        data=new_course
    )

@app.delete("/courses/{course_id}")
def delete_course_by_id(request: Request, course_id: int):
    target_index = -1
    for index, course in enumerate(courses_db):
        if course["id"] == course_id:
            target_index = index
            break
            
    if target_index == -1:
        raise HTTPException(
            status_code=404,
            detail={
                "message": "Lỗi: Không tìm thấy mã khóa học yêu cầu để xóa!",
                "error": "ERR-EDU-02: Target course ID can not be found."
            }
        )
    courses_db.pop(target_index)
    return format_response(
        status_code=200,
        message="Xóa khóa học thành công!",
        path=request.url.path,
        data=None
    )