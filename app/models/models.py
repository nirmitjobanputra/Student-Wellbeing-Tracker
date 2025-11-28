from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql import func
from app.db.base import Base
import uuid


def generate_uuid():
    return str(uuid.uuid4())


class Role(Base):
    __tablename__ = 'Role'
    Role_ID = Column(Integer, primary_key=True)
    Name = Column(String(50), nullable=False, unique=True)
    TimeStampUTC_Create = Column(DateTime, nullable=False, default=func.now())
    TimeStampUTC_Amend = Column(
        DateTime, nullable=False, default=func.now(), onupdate=func.now())
    Role_UID = Column(String(36), nullable=False, default=generate_uuid)


class User(Base):
    __tablename__ = 'User'
    User_ID = Column(Integer, primary_key=True)
    Role_ID = Column(Integer, ForeignKey('Role.Role_ID'), nullable=False)
    Email = Column(String(100), nullable=False, unique=True)
    First_Name = Column(String(50), nullable=False)
    Last_Name = Column(String(50), nullable=False)
    Password = Column(String(60), nullable=False)
    TimeStampUTC_Create = Column(DateTime, nullable=False, default=func.now())
    TimeStampUTC_Amend = Column(
        DateTime, nullable=False, default=func.now(), onupdate=func.now())
    User_UID = Column(String(36), nullable=False, default=generate_uuid)

    role = relationship("Role")


class Student(Base):
    __tablename__ = 'Student'
    Student_ID = Column(Integer, primary_key=True)
    First_Name = Column(String(50), nullable=False)
    Last_Name = Column(String(50), nullable=False)
    TimeStampUTC_Create = Column(DateTime, nullable=False, default=func.now())
    TimeStampUTC_Amend = Column(
        DateTime, nullable=False, default=func.now(), onupdate=func.now())
    Student_UID = Column(String(36), nullable=False, default=generate_uuid)


class Course(Base):
    __tablename__ = 'Course'
    Course_ID = Column(Integer, primary_key=True)
    User_ID = Column(Integer, ForeignKey('User.User_ID'), nullable=False)
    Name = Column(String(50), nullable=False, unique=True)
    TimeStampUTC_Create = Column(DateTime, nullable=False, default=func.now())
    TimeStampUTC_Amend = Column(
        DateTime, nullable=False, default=func.now(), onupdate=func.now())
    Course_UID = Column(String(36), nullable=False, default=generate_uuid)

    user = relationship("User")


class Module(Base):
    __tablename__ = 'Module'
    Module_ID = Column(Integer, primary_key=True)
    Course_ID = Column(Integer, ForeignKey('Course.Course_ID'), nullable=False)
    Name = Column(String(50), nullable=False, unique=True)
    Weeks = Column(Integer, nullable=False)
    SessionsPerWeek = Column(Integer, nullable=False)
    TimeStampUTC_Create = Column(DateTime, nullable=False, default=func.now())
    TimeStampUTC_Amend = Column(
        DateTime, nullable=False, default=func.now(), onupdate=func.now())
    Module_UID = Column(String(36), nullable=False, default=generate_uuid)

    course = relationship("Course")


class StudentCourse(Base):
    __tablename__ = 'StudentCourse'
    StudentCourse_ID = Column(Integer, primary_key=True)
    Course_ID = Column(Integer, ForeignKey('Course.Course_ID'), nullable=False)
    Student_ID = Column(Integer, ForeignKey(
        'Student.Student_ID'), nullable=False)
    TimeStampUTC_Create = Column(DateTime, nullable=False, default=func.now())
    TimeStampUTC_Amend = Column(
        DateTime, nullable=False, default=func.now(), onupdate=func.now())
    StudentCourse_UID = Column(
        String(36), nullable=False, default=generate_uuid)

    course = relationship("Course")
    student = relationship("Student")


class Survey(Base):
    __tablename__ = 'Survey'
    Survey_ID = Column(Integer, primary_key=True)
    Student_ID = Column(Integer, ForeignKey(
        'Student.Student_ID'), nullable=False)
    Date = Column(DateTime, nullable=False, default=func.now())
    StressLevel = Column(Integer, nullable=False)
    AvgSleepHours = Column(Integer, nullable=False)
    TimeStampUTC_Create = Column(DateTime, nullable=False, default=func.now())
    TimeStampUTC_Amend = Column(
        DateTime, nullable=False, default=func.now(), onupdate=func.now())
    Survey_UID = Column(String(36), nullable=False, default=generate_uuid)

    student = relationship("Student")


class AssignmentSubmission(Base):
    __tablename__ = 'AssignmentSubmission'
    AssignmentSubmission_ID = Column(Integer, primary_key=True)
    Assignment_ID = Column(Integer, ForeignKey(
        'Assignment.Assignment_ID'), nullable=False)
    Student_ID = Column(Integer, ForeignKey(
        'Student.Student_ID'), nullable=False)
    SubmittedTime = Column(DateTime, nullable=False)
    GradePercentage = Column(Float, nullable=False)
    TimeStampUTC_Create = Column(DateTime, nullable=False, default=func.now())
    TimeStampUTC_Amend = Column(
        DateTime, nullable=False, default=func.now(), onupdate=func.now())
    AssignmentSubmission_UID = Column(
        String(36), nullable=False, default=generate_uuid)

    student = relationship("Student")
    assignment = relationship("Assignment")


class Attendance(Base):
    __tablename__ = 'Attendance'
    Attendance_ID = Column(Integer, primary_key=True)
    Module_ID = Column(Integer, ForeignKey('Module.Module_ID'), nullable=False)
    Student_ID = Column(Integer, ForeignKey(
        'Student.Student_ID'), nullable=False)
    Week = Column(Integer, nullable=False)
    SessionsAttended = Column(Integer, nullable=False)
    TimeStampUTC_Create = Column(DateTime, nullable=False, default=func.now())
    TimeStampUTC_Amend = Column(
        DateTime, nullable=False, default=func.now(), onupdate=func.now())
    Attendance_UID = Column(String(36), nullable=False, default=generate_uuid)

    module = relationship("Module")
    student = relationship("Student")


class Assignment(Base):
    __tablename__ = 'Assignment'
    Assignment_ID = Column(Integer, primary_key=True)
    Module_ID = Column(Integer, ForeignKey('Module.Module_ID'), nullable=False)
    Name = Column(String(50), nullable=False)
    Deadline = Column(DateTime, nullable=False)
    TimeStampUTC_Create = Column(DateTime, nullable=False, default=func.now())
    TimeStampUTC_Amend = Column(
        DateTime, nullable=False, default=func.now(), onupdate=func.now())
    Assignment_UID = Column(String(36), nullable=False, default=generate_uuid)

    module = relationship("Module")
