from faker import Faker
import random
import uuid
from datetime import date, datetime, timedelta, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.models import Student, Course, Module, StudentCourse, Survey, Assignment, AssignmentSubmission, Attendance

# Database setup
DB_NAME = 'pai_group.db'
DB_URL = f'sqlite:///{DB_NAME}'


def get_engine():
    return create_engine(DB_URL)


def get_session(engine):
    Session = sessionmaker(bind=engine)
    return Session()


def get_now():
    return datetime.now(timezone.utc)


def get_uid():
    return str(uuid.uuid4())


fake_seed = 42
random.seed(fake_seed)
fake = Faker()
Faker.seed(fake_seed)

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
    for sc in student_courses:
        course_modules = modules_by_course.get(sc.Course_ID, [])
        for module in course_modules:
            for week in range(1, module.Weeks + 1):
                max_sessions = module.SessionsPerWeek
                # Most sessions attended, with some absences
                attended = max(0, min(max_sessions, int(
                    random.gauss(max_sessions - 0.5, 1))))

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


if __name__ == "__main__":
    engine = get_engine()
    session = get_session(engine)

    try:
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
