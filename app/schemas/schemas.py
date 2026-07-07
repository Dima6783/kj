from pydantic import BaseModel, EmailStr, ConfigDict
from app.models.user import Role


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role: Role = Role.student
    preferred_lang: str = "tr"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    full_name: str
    role: Role
    preferred_lang: str
    is_active: bool


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ClassGroupCreate(BaseModel):
    name: str
    homeroom_teacher_id: int | None = None


class ClassGroupOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    homeroom_teacher_id: int | None = None


class CourseCreate(BaseModel):
    name: str
    teacher_id: int | None = None
    class_group_id: int | None = None


class CourseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    teacher_id: int | None
    class_group_id: int | None


class EnrollmentCreate(BaseModel):
    student_id: int
    course_id: int


class EnrollmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    student_id: int
    course_id: int


class GradeCreate(BaseModel):
    enrollment_id: int
    term: str = "term1"
    score: float
    weight: float = 1.0


class GradeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    enrollment_id: int
    term: str
    score: float
    weight: float


class LangUpdate(BaseModel):
    preferred_lang: str
