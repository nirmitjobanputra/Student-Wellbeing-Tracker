from app.models.models import Base, Role, User, Course, Student, Module, StudentCourse, Survey, Assignment, AssignmentSubmission, Attendance
from app.enums.user_role import UserRole
import sqlite3
import bcrypt
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import sys
import os
import uuid
from datetime import datetime, timezone, date, timedelta
from faker import Faker
import random

# Ensure project root is on sys.path
PROJECT_ROOT = os.path.dirname(__file__)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# Add app directory to path to avoid conflict with app.py
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))


DB_NAME = 'pai_group.db'
DB_URL = f'sqlite:///{DB_NAME}'
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), 'schema.sql')

# ============================================================================
# HARDCODED TEST CREDENTIALS - For development/testing only
# ============================================================================
# These are the plaintext passwords for the seeded users.
# In production, these would never be stored in code.
TEST_CREDENTIALS = {
    'admin@warwick.ac.uk': 'admin123',
    'ai.director@warwick.ac.uk': 'director123',
    'eng.director@warwick.ac.uk': 'director123',
    'wellbeing@warwick.ac.uk': 'wellbeing123',
}
# ============================================================================

fake_seed = 42
random.seed(fake_seed)
fake = Faker()
Faker.seed(fake_seed)


def get_now():
    return datetime.now(timezone.utc)


def get_uid():
    return str(uuid.uuid4())


def hash_password(plain_password: str) -> str:
    """Hash a password using bcrypt."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(plain_password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def init_db():
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)

    conn = sqlite3.connect(DB_NAME)
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.close()

    engine = create_engine(DB_URL)
    Base.metadata.create_all(engine)
    print(f"Database {DB_NAME} initialized successfully")
    return engine


def seed_initial_data(session):
    # Roles
    admin = Role(Role_ID=1, Name=UserRole.ADMIN.value)
    ai_course_director = Role(
        Role_ID=2, Name=UserRole.AI_COURSE_DIRECTOR.value)
    engineering_course_director = Role(
        Role_ID=3, Name=UserRole.ENGINEERING_COURSE_DIRECTOR.value)
    wellbeing_officer = Role(Role_ID=4, Name=UserRole.WELLBEING_OFFICER.value)
    session.add_all([admin, ai_course_director,
                    engineering_course_director, wellbeing_officer])

    # Users (one per role, with hashed passwords)
    admin_user = User(
        User_ID=1,
        Role_ID=1,  # Admin
        Email='admin@warwick.ac.uk',
        First_Name='Alice',
        Last_Name='Admin',
        Password=hash_password(TEST_CREDENTIALS['admin@warwick.ac.uk'])
    )

    ai_director_user = User(
        User_ID=2,
        Role_ID=2,  # AI Course Director
        Email='ai.director@warwick.ac.uk',
        First_Name='David',
        Last_Name='AI-Director',
        Password=hash_password(TEST_CREDENTIALS['ai.director@warwick.ac.uk'])
    )

    eng_director_user = User(
        User_ID=3,
        Role_ID=3,  # Engineering Course Director
        Email='eng.director@warwick.ac.uk',
        First_Name='Emma',
        Last_Name='Eng-Director',
        Password=hash_password(TEST_CREDENTIALS['eng.director@warwick.ac.uk'])
    )

    wellbeing_user = User(
        User_ID=4,
        Role_ID=4,  # Wellbeing Officer
        Email='wellbeing@warwick.ac.uk',
        First_Name='William',
        Last_Name='Wellbeing',
        Password=hash_password(TEST_CREDENTIALS['wellbeing@warwick.ac.uk'])
    )

    session.add_all([admin_user, ai_director_user,
                    eng_director_user, wellbeing_user])

    # Courses

    AI_course = Course(
        Course_ID=1,
        User_ID=2,  # AI Course Director
        Name='AI Course',
        TimeStampUTC_Create=get_now(),
        TimeStampUTC_Amend=get_now(),
        Course_UID=get_uid()
    )

    Engineering_course = Course(
        Course_ID=2,
        User_ID=3,  # Engineering Course Director
        Name='Engineering Course',
        TimeStampUTC_Create=get_now(),
        TimeStampUTC_Amend=get_now(),
        Course_UID=get_uid()
    )

    session.add_all([AI_course, Engineering_course])

    session.commit()
    print("Initial data seeded.")
    print(f"Created {session.query(Role).count()} roles")
    print(f"Created {session.query(User).count()} users")


# STUDENTS


def insert_students(session, n=50):
    print(f"Inserting {n} students...")
    students = []
    for _ in range(n):
        student = Student(
            First_Name=fake.first_name(),
            Last_Name=fake.last_name(),
            TimeStampUTC_Create=get_now(),
            TimeStampUTC_Amend=get_now(),
            Student_UID=get_uid()
        )
        students.append(student)
    session.add_all(students)
    session.commit()
    print(f"Inserted {len(students)} students.")

# MODULES (formerly courses)


def insert_modules(session):
    print("Inserting modules...")
    # Get existing courses (seeded by seed_db.py)
    courses = session.query(Course).all()
    if not courses:
        print("No courses found. Please run seed_db.py first.")
        return

    # Define modules and assign them to courses
    # We'll assign them round-robin or based on some logic.
    # For simplicity, let's split them between the available courses.

    module_names = [
        "AI Ethics",
        "Cloud Computing Fundamentals",
        "Data Mining",
        "Database Systems Design",
        "Deep Learning",
        "DevOps Practices",
        "FAIR",
        "Industry",
        "Network Security",
        "Programming for Data Science",
        "Software Engineering Principles",
        "Statistics"
    ]

    modules = []
    for i, name in enumerate(module_names):
        # Round robin assignment to courses
        course = courses[i % len(courses)]

        weeks = random.choice([8, 10, 12])
        sessions_per_week = random.choice([1, 2, 3])

        module = Module(
            Course_ID=course.Course_ID,
            Name=name,
            Weeks=weeks,
            SessionsPerWeek=sessions_per_week,
            TimeStampUTC_Create=get_now(),
            TimeStampUTC_Amend=get_now(),
            Module_UID=get_uid()
        )
        modules.append(module)

    session.add_all(modules)
    session.commit()
    print(f"Inserted {len(modules)} modules.")

# STUDENT–COURSE LINKS


def insert_student_courses(session):
    print("Linking students to courses...")
    students = session.query(Student).all()
    courses = session.query(Course).all()

    if not students or not courses:
        print("Need students and courses before creating links.")
        return

    student_courses = []
    for student in students:
        # Assign 1 to max_courses_per_student courses
        chosen_courses = random.sample(courses, 1)

        for course in chosen_courses:
            link = StudentCourse(
                Course_ID=course.Course_ID,
                Student_ID=student.Student_ID,
                TimeStampUTC_Create=get_now(),
                TimeStampUTC_Amend=get_now(),
                StudentCourse_UID=get_uid()
            )
            student_courses.append(link)

    session.add_all(student_courses)
    session.commit()
    print(f"Inserted {len(student_courses)} student-course links.")

# SURVEYS


def insert_surveys(session, n_weeks=12, start_date=date(2025, 1, 6)):
    print("Inserting surveys...")
    students = session.query(Student).all()
    if not students:
        print("Need students before creating surveys.")
        return

    surveys = []
    for week in range(1, n_weeks + 1):
        survey_date = start_date + timedelta(weeks=week - 1)
        # Convert date to datetime for the model
        survey_datetime = datetime.combine(survey_date, datetime.min.time())

        for student in students:
            # Make it more realistic: stress a bit higher near the end
            base_stress = random.randint(1, 5)
            if week > n_weeks * 0.7:
                base_stress = min(5, base_stress + 1)

            # Sleep as integer hours, lower when stress is higher
            if base_stress >= 4:
                avg_sleep = random.randint(4, 7)
            else:
                avg_sleep = random.randint(6, 9)

            survey = Survey(
                Student_ID=student.Student_ID,
                Date=survey_datetime,
                StressLevel=base_stress,
                AvgSleepHours=avg_sleep,
                TimeStampUTC_Create=get_now(),
                TimeStampUTC_Amend=get_now(),
                Survey_UID=get_uid()
            )
            surveys.append(survey)

    session.add_all(surveys)
    session.commit()
    print(f"Inserted {len(surveys)} survey records.")

# ATTENDANCE


def insert_attendance(session):
    print("Inserting attendance...")
    # Attendance is per Module per Student.
    # Student -> Course -> Module

    # Fetch all student-course links
    student_courses = session.query(StudentCourse).all()
    if not student_courses:
        print("Need StudentCourse links.")
        return

    # Pre-fetch modules for each course to avoid N+1 queries
    # Map Course_ID -> List[Module]
    all_modules = session.query(Module).all()
    modules_by_course = {}
    for m in all_modules:
        modules_by_course.setdefault(m.Course_ID, []).append(m)

    attendance_records = []
    
    # Create varied attendance patterns to fill all bins (0-100%)
    student_ids = list(set([sc.Student_ID for sc in student_courses]))
    num_students = len(student_ids)
    
    # Distribute students evenly across attendance ranges
    # This ensures data in all bins for better visualization
    excellent = student_ids[:int(num_students * 0.15)]  # 15% at 90-100%
    very_good = student_ids[int(num_students * 0.15):int(num_students * 0.30)]  # 15% at 75-90%
    good = student_ids[int(num_students * 0.30):int(num_students * 0.50)]  # 20% at 60-75%
    average = student_ids[int(num_students * 0.50):int(num_students * 0.70)]  # 20% at 45-60%
    poor = student_ids[int(num_students * 0.70):int(num_students * 0.85)]  # 15% at 25-45%
    struggling = student_ids[int(num_students * 0.85):]  # 15% at 0-25%
    
    for sc in student_courses:
        course_modules = modules_by_course.get(sc.Course_ID, [])
        for module in course_modules:
            for week in range(1, module.Weeks + 1):
                max_sessions = module.SessionsPerWeek
                
                # Determine attendance based on student category
                if sc.Student_ID in excellent:
                    # 90-100%: Almost perfect attendance
                    attended = max_sessions if random.random() < 0.95 else max(0, max_sessions - 1)
                elif sc.Student_ID in very_good:
                    # 75-90%: Attend most with occasional absences
                    attended = max(0, min(max_sessions, round(random.gauss(max_sessions * 0.82, 0.35))))
                elif sc.Student_ID in good:
                    # 60-75%: Attend more than half consistently
                    attended = max(0, min(max_sessions, round(random.gauss(max_sessions * 0.67, 0.4))))
                elif sc.Student_ID in average:
                    # 45-60%: Attend about half
                    attended = max(0, min(max_sessions, round(random.gauss(max_sessions * 0.52, 0.4))))
                elif sc.Student_ID in poor:
                    # 25-45%: Miss more than attend
                    attended = max(0, min(max_sessions, int(random.gauss(max_sessions * 0.35, 0.4))))
                else:
                    # 0-25%: Rarely attend
                    attended = max(0, min(max_sessions, int(random.gauss(max_sessions * 0.15, 0.3))))

                att = Attendance(
                    Module_ID=module.Module_ID,
                    Student_ID=sc.Student_ID,
                    Week=week,
                    SessionsAttended=attended,
                    TimeStampUTC_Create=get_now(),
                    TimeStampUTC_Amend=get_now(),
                    Attendance_UID=get_uid()
                )
                attendance_records.append(att)

    session.add_all(attendance_records)
    session.commit()
    print(f"Inserted {len(attendance_records)} attendance records.")

# ASSIGNMENTS


def insert_assignments(session, assignments_per_module=3, start_date=date(2025, 1, 6)):
    print("Inserting assignments...")
    modules = session.query(Module).all()
    if not modules:
        print("Need modules before creating assignments.")
        return

    assignments = []
    for module in modules:
        for i in range(1, assignments_per_module + 1):
            name = f"Assignment {i} - {module.Name}"
            # Spread deadlines roughly evenly across module weeks
            week_for_deadline = int(
                (module.Weeks / (assignments_per_module + 1)) * i)
            week_for_deadline = max(1, min(module.Weeks, week_for_deadline))
            deadline_date = start_date + timedelta(weeks=week_for_deadline - 1)
            deadline_datetime = datetime.combine(
                deadline_date, datetime.min.time())

            assignment = Assignment(
                Module_ID=module.Module_ID,
                Name=name,
                Deadline=deadline_datetime,
                TimeStampUTC_Create=get_now(),
                TimeStampUTC_Amend=get_now(),
                Assignment_UID=get_uid()
            )
            assignments.append(assignment)

    session.add_all(assignments)
    session.commit()
    print(f"Inserted {len(assignments)} assignments.")

# ASSIGNMENT SUBMISSIONS


def insert_assignment_submissions(session, submit_prob=0.9):
    print("Inserting assignment submissions...")

    # We need to know which students are taking which assignments.
    # Student -> Course -> Module -> Assignment

    student_courses = session.query(StudentCourse).all()
    if not student_courses:
        print("Need StudentCourse links.")
        return

    # Map Course_ID -> List[Module]
    all_modules = session.query(Module).all()
    modules_by_course = {}
    for m in all_modules:
        modules_by_course.setdefault(m.Course_ID, []).append(m)

    # Map Module_ID -> List[Assignment]
    all_assignments = session.query(Assignment).all()
    assignments_by_module = {}
    for a in all_assignments:
        assignments_by_module.setdefault(a.Module_ID, []).append(a)

    submissions = []
    for sc in student_courses:
        course_modules = modules_by_course.get(sc.Course_ID, [])
        for module in course_modules:
            module_assignments = assignments_by_module.get(
                module.Module_ID, [])
            for assignment in module_assignments:
                if random.random() <= submit_prob:
                    # submit ±2 days around deadline
                    days_offset = random.randint(-2, 2)
                    submitted_dt = assignment.Deadline + \
                        timedelta(days=days_offset)

                    grade = round(random.gauss(75, 10), 1)  # mean 75%, sd 10
                    grade = max(0.0, min(100.0, grade))

                    sub = AssignmentSubmission(
                        Assignment_ID=assignment.Assignment_ID,
                        Student_ID=sc.Student_ID,
                        SubmittedTime=submitted_dt,
                        GradePercentage=grade,
                        TimeStampUTC_Create=get_now(),
                        TimeStampUTC_Amend=get_now(),
                        AssignmentSubmission_UID=get_uid()
                    )
                    submissions.append(sub)

    session.add_all(submissions)
    session.commit()
    print(f"Inserted {len(submissions)} assignment submissions.")


def seed_data(engine):
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        seed_initial_data(session)
        insert_students(session, 50)
        insert_modules(session)
        insert_student_courses(session)
        insert_surveys(session, n_weeks=12, start_date=date(2025, 1, 6))
        insert_attendance(session)
        insert_assignments(session, assignments_per_module=3,
                           start_date=date(2025, 1, 6))
        insert_assignment_submissions(session, submit_prob=0.9)
        print("Data generation complete.")
    except Exception as e:
        session.rollback()
        print(f"An error occurred: {e}")
        raise
    finally:
        session.close()


if __name__ == '__main__':
    engine = init_db()
    seed_data(engine)
