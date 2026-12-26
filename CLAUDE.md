# SemesTrack

## Learning context

I'm following this lecture/tutorial for this project: <https://youtu.be/SR5NYCdzKkc>

I want to follow along with it and create my own API with the features that I want (described below).

## Business logic

### Sections

- **Study:** organized by subject/course.
- **Assignment deadlines:** latest deadlines listed on top.
- **Tests / quizzes / exams:** record and track scores, along with the dates of upcoming tests and exams.
- **Courses / skills:** the user tracks their progress in different skill development.
- **Other important dates.**

### Study materials

Each section has subsections for different types of study material, with the format chosen by the user (notes, books, video lecture links, etc.).

### Integrations and platform requirements

- **Calendar sync:** sync the user's calendar with the events and dates in the application.
- **File storage:** store uploads on persistent storage, with a reference to the location in the database.
- **Authentication:** Google login.
- **Performance:** high performance under concurrent access.
