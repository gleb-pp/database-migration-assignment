from pymongo import MongoClient
import csv

client = MongoClient('mongodb://mongo:27017')
# client = MongoClient("mongodb://127.0.0.1:27017/")
db = client["university_db"]

result = db.section.aggregate([
    # FILTER (WHERE i.dept_name = 'Comp. Sci.' AND s.semester = 'Spring' AND s.year = 2023)
    {"$match": {"semester": "Spring", "year": 2023}},

    # LOOKUP teachers
    {"$lookup": {"from": "teaches", "localField": "_id", "foreignField": "section_id", "as": "teaching"}},

    # UNWIND teaching (flattern the array)
    {"$unwind": "$teaching"},

    # LOOKUP instructor
    {"$lookup": {"from": "instructor", "localField": "teaching.instructor_id", "foreignField": "_id", "as": "instructor"}},

    # UNWIND instructor (flattern the array)
    {"$unwind": "$instructor"},

    # FILTER (WHERE i.dept_name = 'Comp. Sci.' AND s.semester = 'Spring' AND s.year = 2023)
    {"$match": {"instructor.dept_name": "Comp. Sci."}},

    # LOOKUP takes
    {"$lookup": {"from": "takes", "localField": "_id", "foreignField": "section_id", "as": "enrollments"}},

    # count the number of enrollments
    {"$addFields": {"enroll_count": {"$size": "$enrollments"}}},

    # LOOKUP course
    {"$lookup": {"from": "course", "localField": "course_id", "foreignField": "_id", "as": "course"}},

    # UNWIND course (flattern the array)
    {"$unwind": "$course"},

    # GROUP by i.ID, i.name, i.dept_name
    {"$group": {"_id": "$instructor._id", "name": {"$first": "$instructor.name"}, "dept_name": {"$first": "$instructor.dept_name"}, "total_credits_taught": {"$sum": {"$multiply": ["$course.credits", "$enroll_count"]}}, "total_enrollments": {"$sum": "$enroll_count"}}},

    # ORDER BY total_credits_taught DESC
    {"$sort": {"total_credits_taught": -1}},

    # LIMIT 3
    {"$limit": 3},

    # PROJECT the result
    {"$project": {"ID": "$_id", "name": 1, "dept_name": 1, "total_credits_taught": 1, "total_enrollments": 1, "_id": 0}}
])

with open("q2.csv", "w", newline='') as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(['id', 'name', 'dept_name', 'total_credits_taught', 'total_enrollments'])
    for doc in result:
        writer.writerow([doc['ID'], doc['name'], doc['dept_name'], doc['total_credits_taught'], doc['total_enrollments']])

print("CSV output generated as 'q2.csv'.")