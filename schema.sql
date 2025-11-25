-- Enable foreign keys (do this right after connecting in Python as well)
PRAGMA foreign_keys = ON;

-----------------------------------------------------------------------
-- Core entities
-----------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS roles (
    role_id   INTEGER PRIMARY KEY,
    role_name TEXT NOT NULL UNIQUE   -- e.g. 'student', 'director', 'admin'
);

CREATE TABLE IF NOT EXISTS students (
    student_id   INTEGER PRIMARY KEY,
    student_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS course_directors (
    director_id   INTEGER PRIMARY KEY,
    director_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS courses (
    course_id         INTEGER PRIMARY KEY,
    course_name       TEXT NOT NULL,
    weeks             INTEGER NOT NULL CHECK (weeks > 0),
    sessions_per_week INTEGER NOT NULL CHECK (sessions_per_week > 0),
    director_id       INTEGER,
    FOREIGN KEY (director_id)
        REFERENCES course_directors(director_id)
);

-----------------------------------------------------------------------
-- Relationships (Student–Course, Weekly Survey, Weekly Attendance)
-----------------------------------------------------------------------

-- Student Course (your group's "Student Course" table)
CREATE TABLE IF NOT EXISTS enrolments (
    enrolment_id INTEGER PRIMARY KEY,
    student_id   INTEGER NOT NULL,
    course_id    INTEGER NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (course_id)  REFERENCES courses(course_id),
    UNIQUE(student_id, course_id)
);

-- Survey (Weekly)
CREATE TABLE IF NOT EXISTS weekly_survey (
    survey_id       INTEGER PRIMARY KEY,
    student_id      INTEGER NOT NULL,
    survey_date     DATE NOT NULL,
    week_num        INTEGER NOT NULL,
    stress_level    INTEGER NOT NULL CHECK (stress_level BETWEEN 1 AND 5),
    avg_hours_sleep REAL CHECK (avg_hours_sleep BETWEEN 0 AND 24),
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);

-- Attendance (Weekly)
CREATE TABLE IF NOT EXISTS weekly_attendance (
    attendance_id     INTEGER PRIMARY KEY,
    student_id        INTEGER NOT NULL,
    course_id         INTEGER NOT NULL,
    week_num          INTEGER NOT NULL,
    sessions_attended INTEGER NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (course_id)  REFERENCES courses(course_id),
    UNIQUE(student_id, course_id, week_num)
);

-----------------------------------------------------------------------
-- Assignments & Submissions
-----------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS assignments (
    assignment_id INTEGER PRIMARY KEY,
    course_id     INTEGER NOT NULL,
    name          TEXT NOT NULL,
    deadline      DATE NOT NULL,      -- store as 'YYYY-MM-DD'
    FOREIGN KEY (course_id) REFERENCES courses(course_id)
);

CREATE TABLE IF NOT EXISTS assignment_submissions (
    submission_id     INTEGER PRIMARY KEY,
    assignment_id     INTEGER NOT NULL,
    student_id        INTEGER NOT NULL,
    submitted_time    TEXT NOT NULL,  -- ISO datetime string 'YYYY-MM-DD HH:MM:SS'
    grade_percentage  REAL CHECK (grade_percentage BETWEEN 0 AND 100),
    FOREIGN KEY (assignment_id) REFERENCES assignments(assignment_id),
    FOREIGN KEY (student_id)   REFERENCES students(student_id)
);
