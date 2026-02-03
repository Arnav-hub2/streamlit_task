CREATE DATABASE IF NOT EXISTS student_performance;
USE student_performance;

CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    age INT,
    subject VARCHAR(50),
    marks INT
);
