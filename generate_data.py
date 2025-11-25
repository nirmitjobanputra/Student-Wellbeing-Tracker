import sqlite3
from faker import Faker
import random
from datetime import date, datetime, timedelta

DB_PATH = "PAI_Group.db"

fake = Faker()
Faker.seed(42)   # makes synthetic data the same every time
random.seed(42)


# ---------- ROLES ----------

def insert_roles():
    """Insert basic roles into Role table."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    roles = [("student",), ("director",), ("admin",)]
    cur.executemany(
        "INSERT OR IGNORE INTO Role (Name) VALUES (?);",
        roles
    )

    conn.commit()
    conn.close()
    print("Roles inserted.")


# ---------- STUDENTS ----------

def insert_students(n=50):
    """Insert fake students into Student table."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    students = [(fake.first_name(), fake.last_name()) for _ in range(n)]

    cur.executemany(
        "INSERT INTO Student (First_Name, Last_Name) VALUES (?, ?);",
        students
    )

    conn.commit()
    conn.close()
    print(f"{n} students inserted.")


# ---------- USERS (DIRECTORS / ADMINS) ----------

def _get_role_id(cur, role_name: str) -> int:
    cur.execute("SELECT Role_ID FROM Role WHERE Name = ?;", (role_name,))
    row = cur.fetchone()
    if row is None:
        raise ValueError(f"Role '{role_name}' not found. Did you run insert_roles() first?")
    return row[0]


def insert_users(n_directors=7, n_admins=2):
    """
    Insert fake users into [User] table.
    Directors will be used as course owners (FK in Course.User_ID).
    """
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    director_role_id = _get_role_id(cur, "director")
    admin_role_id = _get_role_id(cur, "admin")

    users = []

    # Directors
    for _ in range(n_directors):
        first = fake.first_name()
        last = fake.last_name()
        email = fake.unique.email()
        password = fake.password(length=12)
        users.append((director_role_id, email, first, last, password))

    # Admins
    for _ in range(n_admins):
        first = fake.first_name()
        last = fake.last_name()
        email = fake.unique.email()
        password = fake.password(length=12)
        users.append((admin_role_id, email, first, last, password))

    cur.executemany(
        """
        INSERT INTO [User] (Role_ID, Email, First_Name, Last_Name, Password)
        VALUES (?, ?, ?, ?, ?);
        """,
        users
    )

    conn.commit()
    conn.close()
    print(f"{n_directors} directors and {n_admins} admins inserted.")


# ---------- COURSES ----------

def insert_courses():
    """
    Insert courses into Course table.
    Each course is assigned to a director user.
    """
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Get director users
    cur.execute(
        """
        SELECT u.User_ID
        FROM [User] u
        JOIN Role r ON u.Role_ID = r.Role_ID
        WHERE r.Name = 'director'
        ORDER BY u.User_ID;
        """
    )
    director_ids = [row[0] for row in cur.fetchall()]

    course_names = [
        "Deep Learning",
        "FAIR",
        "Industry",
        "AI Ethics",
        "Statistics",
        "Programming for Data Science",
        "Data Mining"
    ]

    if len(director_ids) < len(course_names):
        conn.close()
        raise ValueError(
            f"Need at least {len(course_names)} director users, "
            f"but found only {len(director_ids)}."
        )

    courses = []
    # Pair each course with a unique director user
    for name, user_id in zip(course_names, director_ids):
        weeks = random.choice([8, 10, 12])          # e.g. 8, 10, or 12 weeks
        sessions_per_week = random.choice([1, 2, 3])
        courses.append((user_id, name, weeks, sessions_per_week))

    cur.executemany(
        """
        INSERT INTO Course (User_ID, Name, Weeks, SessionsPerWeek)
        VALUES (?, ?, ?, ?);
        """,
        courses
    )

    conn.commit()
    conn.close()
    print(f"{len(courses)} courses inserted (1 director user per course).")


# ---------- STUDENT–COURSE LINKS ----------

def insert_student_courses(max_courses_per_student=1):
    """
    Link each student to 1–max_courses_per_student random courses in StudentCourse.
    """
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT Student_ID FROM Student;")
    student_ids = [row[0] for row in cur.fetchall()]

    cur.execute("SELECT Course_ID FROM Course;")
    course_ids = [row[0] for row in cur.fetchall()]

    if not student_ids or not course_ids:
        conn.close()
        raise ValueError("Need students and courses before creating StudentCourse links.")

    links = []
    for sid in student_ids:
        k = random.randint(1, min(max_courses_per_student, len(course_ids)))
        chosen_courses = random.sample(course_ids, k)
        for cid in chosen_courses:
            # Table is (Course_ID, Student_ID)
            links.append((cid, sid))

    cur.executemany(
        "INSERT INTO StudentCourse (Course_ID, Student_ID) VALUES (?, ?);",
        links
    )

    conn.commit()
    conn.close()
    print(f"{len(links)} student–course links inserted.")


# ---------- SURVEYS ----------

def insert_surveys(n_weeks=12, start_date=date(2025, 1, 6)):
    """
    One survey per student per week.
    Uses Survey(Student_ID, Date, StressLevel, AvgSleepHours).
    """
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT Student_ID FROM Student;")
    student_ids = [row[0] for row in cur.fetchall()]

    if not student_ids:
        conn.close()
        raise ValueError("Need students before creating surveys.")

    surveys = []
    for week in range(1, n_weeks + 1):
        survey_date = start_date + timedelta(weeks=week - 1)
        for sid in student_ids:
            # Make it more realistic: stress a bit higher near the end
            base_stress = random.randint(1, 5)
            if week > n_weeks * 0.7:
                base_stress = min(5, base_stress + 1)

            # Sleep as integer hours, lower when stress is higher
            if base_stress >= 4:
                avg_sleep = random.randint(4, 7)
            else:
                avg_sleep = random.randint(6, 9)

            surveys.append(
                (sid, survey_date.isoformat(), base_stress, avg_sleep)
            )

    cur.executemany(
        """
        INSERT INTO Survey (Student_ID, Date, StressLevel, AvgSleepHours)
        VALUES (?, ?, ?, ?);
        """,
        surveys
    )

    conn.commit()
    conn.close()
    print(f"{len(surveys)} survey records inserted.")


# ---------- ATTENDANCE ----------

def insert_attendance():
    """
    Attendance per student–course per week, based on Course.Weeks and SessionsPerWeek.
    Fills Attendance(Course_ID, Student_ID, Week, SessionsAttended).
    """
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute(
        """
        SELECT sc.Student_ID, sc.Course_ID, c.Weeks, c.SessionsPerWeek
        FROM StudentCourse sc
        JOIN Course c ON sc.Course_ID = c.Course_ID;
        """
    )
    rows = cur.fetchall()

    if not rows:
        conn.close()
        raise ValueError("Need StudentCourse and Course data before creating Attendance.")

    attendance_rows = []
    for student_id, course_id, n_weeks, sessions_per_week in rows:
        for week in range(1, n_weeks + 1):
            max_sessions = sessions_per_week
            # Most sessions attended, with some absences
            attended = max(0, min(max_sessions, int(random.gauss(max_sessions - 0.5, 1))))
            attendance_rows.append((course_id, student_id, week, attended))

    cur.executemany(
        """
        INSERT INTO Attendance (Course_ID, Student_ID, Week, SessionsAttended)
        VALUES (?, ?, ?, ?);
        """,
        attendance_rows
    )

    conn.commit()
    conn.close()
    print(f"{len(attendance_rows)} attendance records inserted.")


# ---------- ASSIGNMENTS ----------

def insert_assignments(assignments_per_course=3, start_date=date(2025, 1, 6)):
    """
    Create a few assignments per course with deadlines spread over the term.
    Uses Assignment(Course_ID, Name, Deadline).
    """
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT Course_ID, Weeks FROM Course;")
    courses = cur.fetchall()

    if not courses:
        conn.close()
        raise ValueError("Need courses before creating assignments.")

    assignment_rows = []
    for course_id, n_weeks in courses:
        for i in range(1, assignments_per_course + 1):
            name = f"Assignment {i}"
            # Spread deadlines roughly evenly across course weeks
            week_for_deadline = int((n_weeks / (assignments_per_course + 1)) * i)
            week_for_deadline = max(1, min(n_weeks, week_for_deadline))
            deadline = start_date + timedelta(weeks=week_for_deadline - 1)
            assignment_rows.append(
                (course_id, name, deadline.isoformat())
            )

    cur.executemany(
        """
        INSERT INTO Assignment (Course_ID, Name, Deadline)
        VALUES (?, ?, ?);
        """,
        assignment_rows
    )

    conn.commit()
    conn.close()
    print(f"{len(assignment_rows)} assignments inserted.")


# ---------- ASSIGNMENT SUBMISSIONS ----------

def insert_assignment_submissions(submit_prob=0.9):
    """
    Create assignment submissions with grades for students who are enrolled in the course.
    Uses AssignmentSubmission(Assignment_ID, Student_ID, SubmittedTime, GradePercentage).
    """
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Enrolments
    cur.execute("SELECT Student_ID, Course_ID FROM StudentCourse;")
    enrolments = cur.fetchall()

    # Assignments
    cur.execute("SELECT Assignment_ID, Course_ID, Deadline FROM Assignment;")
    assignments = cur.fetchall()

    if not enrolments or not assignments:
        conn.close()
        raise ValueError("Need StudentCourse and Assignment data before creating submissions.")

    assignment_by_course = {}
    for assignment_id, course_id, deadline in assignments:
        assignment_by_course.setdefault(course_id, []).append(
            (assignment_id, deadline)
        )

    submissions = []
    for student_id, course_id in enrolments:
        course_assignments = assignment_by_course.get(course_id, [])
        for assignment_id, deadline in course_assignments:
            if random.random() <= submit_prob:
                deadline_dt = datetime.fromisoformat(deadline)
                days_offset = random.randint(-2, 2)   # submit ±2 days around deadline
                submitted_dt = deadline_dt + timedelta(days=days_offset)

                grade = round(random.gauss(75, 10), 1)  # mean 75%, sd 10
                grade = max(0.0, min(100.0, grade))

                submissions.append(
                    (
                        assignment_id,
                        student_id,
                        submitted_dt.strftime("%Y-%m-%d %H:%M:%S"),
                        grade,
                    )
                )

    cur.executemany(
        """
        INSERT INTO AssignmentSubmission
            (Assignment_ID, Student_ID, SubmittedTime, GradePercentage)
        VALUES (?, ?, ?, ?);
        """,
        submissions
    )

    conn.commit()
    conn.close()
    print(f"{len(submissions)} assignment submissions inserted.")


# ---------- MAIN ----------

if __name__ == "__main__":
    # Run everything in a sensible order
    insert_roles()
    insert_students(50)
    insert_users(n_directors=7, n_admins=2)
    insert_courses()
    insert_student_courses(max_courses_per_student=1)
    insert_surveys(n_weeks=12, start_date=date(2025, 1, 6))
    insert_attendance()
    insert_assignments(assignments_per_course=3, start_date=date(2025, 1, 6))
    insert_assignment_submissions(submit_prob=0.9)
