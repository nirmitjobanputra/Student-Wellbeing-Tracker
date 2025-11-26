import sqlite3
from faker import Faker
import random
import uuid
from datetime import date, datetime, timedelta, timezone


def get_now_str():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def get_uid():
    return str(uuid.uuid4())


DB_PATH = "pai_group.db"

fake = Faker()
Faker.seed(42)   # makes synthetic data the same every time
random.seed(42)

# STUDENTS


def insert_students(n=50):
    # Insert fake students into Student table.
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    students = []
    for _ in range(n):
        now = get_now_str()
        students.append((
            fake.first_name(),
            fake.last_name(),
            now,
            now,
            get_uid()
        ))

    cur.executemany(
        "INSERT INTO Student (First_Name, Last_Name, TimeStampUTC_Create, TimeStampUTC_Amend, Student_UID) VALUES (?, ?, ?, ?, ?);",
        students
    )

    conn.commit()
    conn.close()
    print(f"{n} students inserted.")


# USERS (DIRECTORS / ADMINS)

def _get_role_id(cur, role_name: str) -> int:
    cur.execute("SELECT Role_ID FROM Role WHERE Name = ?;", (role_name,))
    row = cur.fetchone()
    if row is None:
        raise ValueError(
            f"Role '{role_name}' not found. Did you run insert_roles() first?")
    return row[0]

# COURSES


def insert_courses():

    # Insert courses into Course table.
    # Each course is assigned to a director user.

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Get director users (AI and Engineering)
    cur.execute(
        """
        SELECT u.User_ID
        FROM [User] u
        JOIN Role r ON u.Role_ID = r.Role_ID
        WHERE r.Name IN ('AI Course Director', 'Engineering Course Director')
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

    if not director_ids:
        conn.close()
        raise ValueError("No director users found. Did you run seed_db.py?")

    courses = []
    # Assign courses to directors in a round-robin fashion
    for i, name in enumerate(course_names):
        user_id = director_ids[i % len(director_ids)]
        weeks = random.choice([8, 10, 12])          # e.g. 8, 10, or 12 weeks
        sessions_per_week = random.choice([1, 2, 3])
        now = get_now_str()
        courses.append(
            (user_id, name, weeks, sessions_per_week, now, now, get_uid()))

    cur.executemany(
        """
        INSERT OR IGNORE INTO Course (User_ID, Name, Weeks, SessionsPerWeek, TimeStampUTC_Create, TimeStampUTC_Amend, Course_UID)
        VALUES (?, ?, ?, ?, ?, ?, ?);
        """,
        courses
    )

    conn.commit()
    conn.close()
    print(f"{len(courses)} courses inserted (1 director user per course).")


# STUDENT–COURSE LINKS

def insert_student_courses(max_courses_per_student=1):

    # Link each student to 1–max_courses_per_student random courses in StudentCourse.

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT Student_ID FROM Student;")
    student_ids = [row[0] for row in cur.fetchall()]

    cur.execute("SELECT Course_ID FROM Course;")
    course_ids = [row[0] for row in cur.fetchall()]

    if not student_ids or not course_ids:
        conn.close()
        raise ValueError(
            "Need students and courses before creating StudentCourse links.")

    links = []
    for sid in student_ids:
        k = random.randint(1, min(max_courses_per_student, len(course_ids)))
        chosen_courses = random.sample(course_ids, k)
        for cid in chosen_courses:
            # Table is (Course_ID, Student_ID)
            now = get_now_str()
            links.append((cid, sid, now, now, get_uid()))

    cur.executemany(
        "INSERT INTO StudentCourse (Course_ID, Student_ID, TimeStampUTC_Create, TimeStampUTC_Amend, StudentCourse_UID) VALUES (?, ?, ?, ?, ?);",
        links
    )

    conn.commit()
    conn.close()
    print(f"{len(links)} student–course links inserted.")


# SURVEYS

def insert_surveys(n_weeks=12, start_date=date(2025, 1, 6)):

    # One survey per student per week.
    # Uses Survey(Student_ID, Date, StressLevel, AvgSleepHours).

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

            now = get_now_str()
            surveys.append(
                (sid, survey_date.isoformat(), base_stress,
                 avg_sleep, now, now, get_uid())
            )

    cur.executemany(
        """
        INSERT INTO Survey (Student_ID, Date, StressLevel, AvgSleepHours, TimeStampUTC_Create, TimeStampUTC_Amend, Survey_UID)
        VALUES (?, ?, ?, ?, ?, ?, ?);
        """,
        surveys
    )

    conn.commit()
    conn.close()
    print(f"{len(surveys)} survey records inserted.")


# ATTENDANCE

def insert_attendance():

    # Attendance per student–course per week, based on Course.Weeks and SessionsPerWeek.
    # Fills Attendance(Course_ID, Student_ID, Week, SessionsAttended).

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
        raise ValueError(
            "Need StudentCourse and Course data before creating Attendance.")

    attendance_rows = []
    for student_id, course_id, n_weeks, sessions_per_week in rows:
        for week in range(1, n_weeks + 1):
            max_sessions = sessions_per_week
            # Most sessions attended, with some absences
            attended = max(0, min(max_sessions, int(
                random.gauss(max_sessions - 0.5, 1))))
            now = get_now_str()
            attendance_rows.append(
                (course_id, student_id, week, attended, now, now, get_uid()))

    cur.executemany(
        """
        INSERT INTO Attendance (Course_ID, Student_ID, Week, SessionsAttended, TimeStampUTC_Create, TimeStampUTC_Amend, Attendance_UID)
        VALUES (?, ?, ?, ?, ?, ?, ?);
        """,
        attendance_rows
    )

    conn.commit()
    conn.close()
    print(f"{len(attendance_rows)} attendance records inserted.")


# ASSIGNMENTS

def insert_assignments(assignments_per_course=3, start_date=date(2025, 1, 6)):

    # Create a few assignments per course with deadlines spread over the term.
    # Uses Assignment(Course_ID, Name, Deadline).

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
            week_for_deadline = int(
                (n_weeks / (assignments_per_course + 1)) * i)
            week_for_deadline = max(1, min(n_weeks, week_for_deadline))
            deadline = start_date + timedelta(weeks=week_for_deadline - 1)
            now = get_now_str()
            assignment_rows.append(
                (course_id, name, deadline.isoformat(), now, now, get_uid())
            )

    cur.executemany(
        """
        INSERT INTO Assignment (Course_ID, Name, Deadline, TimeStampUTC_Create, TimeStampUTC_Amend, Assignment_UID)
        VALUES (?, ?, ?, ?, ?, ?);
        """,
        assignment_rows
    )

    conn.commit()
    conn.close()
    print(f"{len(assignment_rows)} assignments inserted.")


# ASSIGNMENT SUBMISSIONS

def insert_assignment_submissions(submit_prob=0.9):

    # Create assignment submissions with grades for students who are enrolled in the course.
    # Uses AssignmentSubmission(Assignment_ID, Student_ID, SubmittedTime, GradePercentage).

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
        raise ValueError(
            "Need StudentCourse and Assignment data before creating submissions.")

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
                # submit ±2 days around deadline
                days_offset = random.randint(-2, 2)
                submitted_dt = deadline_dt + timedelta(days=days_offset)

                grade = round(random.gauss(75, 10), 1)  # mean 75%, sd 10
                grade = max(0.0, min(100.0, grade))

                now = get_now_str()
                submissions.append(
                    (
                        assignment_id,
                        student_id,
                        submitted_dt.strftime("%Y-%m-%d %H:%M:%S"),
                        grade,
                        now,
                        now,
                        get_uid()
                    )
                )

    cur.executemany(
        """
        INSERT INTO AssignmentSubmission
            (Assignment_ID, Student_ID, SubmittedTime, GradePercentage, TimeStampUTC_Create, TimeStampUTC_Amend, AssignmentSubmission_UID)
        VALUES (?, ?, ?, ?, ?, ?, ?);
        """,
        submissions
    )

    conn.commit()
    conn.close()
    print(f"{len(submissions)} assignment submissions inserted.")


# MAIN

if __name__ == "__main__":
    # Generate the data
    insert_students(50)
    insert_courses()
    insert_student_courses(max_courses_per_student=1)
    insert_surveys(n_weeks=12, start_date=date(2025, 1, 6))
    insert_attendance()
    insert_assignments(assignments_per_course=3, start_date=date(2025, 1, 6))
    insert_assignment_submissions(submit_prob=0.9)
