import sqlite3
from faker import Faker
import random
from datetime import date, datetime, timedelta

DB_PATH = "PAI_Group.db"

fake = Faker()
Faker.seed(42)   # makes synthetic data the same every time
random.seed(42)

# Insert basic roles into the roles table.
def insert_roles():
    
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    roles = [("student",), ("director",), ("admin",)]
    cur.executemany(
        "INSERT OR IGNORE INTO roles (role_name) VALUES (?);",
        roles
    )

    conn.commit()
    conn.close()
    print("Roles inserted.")

# Insert fake students into the students table.
def insert_students(n=50):
    
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    students = [(fake.name(),) for _ in range(n)]

    cur.executemany(
        "INSERT INTO students (student_name) VALUES (?);",
        students
    )

    conn.commit()
    conn.close()
    print(f"{n} students inserted.")

# Insert fake course directors into the course_directors table.
def insert_course_directors(n=7):
    
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    directors = [(fake.name(),) for _ in range(n)]

    cur.executemany(
        "INSERT INTO course_directors (director_name) VALUES (?);",
        directors
    )

    conn.commit()
    conn.close()
    print(f"{n} course directors inserted.")

# Insert courses into the courses table, one unique director per course.
def insert_courses():
    
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Get the director IDs in a stable order
    cur.execute("SELECT director_id FROM course_directors ORDER BY director_id;")
    director_rows = cur.fetchall()
    director_ids = [row[0] for row in director_rows]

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
            f"Need at least {len(course_names)} course directors, "
            f"but found only {len(director_ids)}."
        )

    courses = []
    # Pair each course with a unique director
    for name, director_id in zip(course_names, director_ids):
        weeks = random.choice([8, 10, 12])          # e.g. 8, 10, or 12 weeks
        sessions_per_week = random.choice([1, 2, 3])
        courses.append((name, weeks, sessions_per_week, director_id))

    cur.executemany(
        """
        INSERT INTO courses (course_name, weeks, sessions_per_week, director_id)
        VALUES (?, ?, ?, ?);
        """,
        courses
    )

    conn.commit()
    conn.close()
    print(f"{len(courses)} courses inserted (1 director per course).")

# Link each student to 1–max_courses_per_student random courses.
def insert_enrolments(max_courses_per_student=1):
    
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT student_id FROM students;")
    student_ids = [row[0] for row in cur.fetchall()]

    cur.execute("SELECT course_id FROM courses;")
    course_ids = [row[0] for row in cur.fetchall()]

    if not student_ids or not course_ids:
        conn.close()
        raise ValueError("Need students and courses before creating enrolments.")

    enrolments = []
    for sid in student_ids:
        k = random.randint(1, min(max_courses_per_student, len(course_ids)))
        chosen_courses = random.sample(course_ids, k)
        for cid in chosen_courses:
            enrolments.append((sid, cid))

    cur.executemany(
        "INSERT OR IGNORE INTO enrolments (student_id, course_id) VALUES (?, ?);",
        enrolments
    )

    conn.commit()
    conn.close()
    print(f"{len(enrolments)} enrolments inserted.")


def insert_weekly_surveys(n_weeks=12, start_date=date(2025, 1, 6)):
    """One survey per student per week."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT student_id FROM students;")
    student_ids = [row[0] for row in cur.fetchall()]

    if not student_ids:
        conn.close()
        raise ValueError("Need students before creating weekly surveys.")

    surveys = []
    for week in range(1, n_weeks + 1):
        survey_date = start_date + timedelta(weeks=week - 1)
        for sid in student_ids:
            # Make it more realistic stress a bit higher near the end
            base_stress = random.randint(1, 5)
            if week > n_weeks * 0.7:
                base_stress = min(5, base_stress + 1)

            # Sleep slightly lower when stress is higher
            avg_sleep = round(random.uniform(5.0, 8.5), 1)
            if base_stress >= 4:
                avg_sleep = round(random.uniform(4.0, 7.0), 1)

            surveys.append(
                (sid, survey_date.isoformat(), week, base_stress, avg_sleep)
            )

    cur.executemany(
        """
        INSERT INTO weekly_survey (
            student_id, survey_date, week_num, stress_level, avg_hours_sleep
        ) VALUES (?, ?, ?, ?, ?);
        """,
        surveys
    )

    conn.commit()
    conn.close()
    print(f"{len(surveys)} weekly survey records inserted.")


def insert_weekly_attendance():
    """Attendance per enrolment per week, based on course weeks and sessions_per_week."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        SELECT e.student_id, e.course_id, c.weeks, c.sessions_per_week
        FROM enrolments e
        JOIN courses c ON e.course_id = c.course_id;
    """)
    rows = cur.fetchall()

    if not rows:
        conn.close()
        raise ValueError("Need enrolments and courses before creating attendance.")

    attendance_rows = []
    for student_id, course_id, n_weeks, sessions_per_week in rows:
        for week in range(1, n_weeks + 1):
            # Assume most students attend most sessions, but with some absence
            max_sessions = sessions_per_week
            attended = max(0, min(max_sessions, int(random.gauss(max_sessions - 0.5, 1))))
            attendance_rows.append(
                (student_id, course_id, week, attended)
            )

    cur.executemany(
        """
        INSERT OR IGNORE INTO weekly_attendance
            (student_id, course_id, week_num, sessions_attended)
        VALUES (?, ?, ?, ?);
        """,
        attendance_rows
    )

    conn.commit()
    conn.close()
    print(f"{len(attendance_rows)} weekly attendance records inserted.")


def insert_assignments(assignments_per_course=3, start_date=date(2025, 1, 6)):
    """Create a few assignments per course with deadlines spread over the term."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT course_id, weeks FROM courses;")
    courses = cur.fetchall()

    if not courses:
        conn.close()
        raise ValueError("Need courses before creating assignments.")

    assignment_rows = []
    for course_id, n_weeks in courses:
        for i in range(1, assignments_per_course + 1):
            name = f"Assignment {i}"
            # Spread deadlines across the course weeks
            week_for_deadline = int((n_weeks / (assignments_per_course + 1)) * i)
            week_for_deadline = max(1, min(n_weeks, week_for_deadline))
            deadline = start_date + timedelta(weeks=week_for_deadline - 1)
            assignment_rows.append(
                (course_id, name, deadline.isoformat())
            )

    cur.executemany(
        """
        INSERT INTO assignments (course_id, name, deadline)
        VALUES (?, ?, ?);
        """,
        assignment_rows
    )

    conn.commit()
    conn.close()
    print(f"{len(assignment_rows)} assignments inserted.")


def insert_assignment_submissions(submit_prob=0.9):
    """Create assignment submissions with grades for students who are enrolled in the course."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Get enrolments: which student is on which course
    cur.execute("SELECT student_id, course_id FROM enrolments;")
    enrolments = cur.fetchall()

    # Get assignments per course
    cur.execute("SELECT assignment_id, course_id, deadline FROM assignments;")
    assignments = cur.fetchall()

    if not enrolments or not assignments:
        conn.close()
        raise ValueError("Need enrolments and assignments before creating submissions.")

    assignment_by_course = {}
    for assignment_id, course_id, deadline in assignments:
        assignment_by_course.setdefault(course_id, []).append(
            (assignment_id, deadline)
        )

    submissions = []
    for student_id, course_id in enrolments:
        course_assignments = assignment_by_course.get(course_id, [])
        for assignment_id, deadline in course_assignments:
            # Decide if the student submits (most do)
            if random.random() <= submit_prob:
                # Submit on or near the deadline
                deadline_dt = datetime.fromisoformat(deadline)
                days_offset = random.randint(-2, 2)   # 2 days early/late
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
        INSERT INTO assignment_submissions
            (assignment_id, student_id, submitted_time, grade_percentage)
        VALUES (?, ?, ?, ?);
        """,
        submissions
    )

    conn.commit()
    conn.close()
    print(f"{len(submissions)} assignment submissions inserted.")


if __name__ == "__main__":
    # Run everything in a sensible order
    insert_roles()
    insert_students(50)
    insert_course_directors(7)
    insert_courses()
    insert_enrolments(max_courses_per_student=1)
    insert_weekly_surveys(n_weeks=12, start_date=date(2025, 1, 6))
    insert_weekly_attendance()
    insert_assignments(assignments_per_course=3, start_date=date(2025, 1, 6))
    insert_assignment_submissions(submit_prob=0.9)
