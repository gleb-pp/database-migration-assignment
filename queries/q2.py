from pymongo import MongoClient
import csv

client = MongoClient('mongodb://mongo:27017')
db = client["university_db"]

result = db.section.aggregate([
    {"$match": {"semester": "Spring", "year": 2023}},
    
    {"$lookup": {"from": "teaches", "localField": "_id", "foreignField": "section_id", "as": "teaching"}},
    
    {"$unwind": "$teaching"},
    
    {"$lookup": {"from": "instructor", "localField": "teaching.instructor_id", "foreignField": "_id", "as": "instructor"}},
    
    {"$unwind": "$instructor"},
    
    {"$match": {"instructor.dept_name": "Comp. Sci."}},
    
    {"$lookup": {"from": "takes", "localField": "_id", "foreignField": "section_id", "as": "enrollments"}},
    
    {"$addFields": {"enroll_count": {"$size": "$enrollments"}}},
    
    {"$lookup": {"from": "course", "localField": "course_id", "foreignField": "_id", "as": "course"}},
    
    {"$unwind": "$course"},
    
    {"$group": {"_id": "$instructor._id", "name": {"$first": "$instructor.name"}, "dept_name": {"$first": "$instructor.dept_name"}, "total_credits_taught": {"$sum": {"$multiply": ["$course.credits", "$enroll_count"]}}, "total_enrollments": {"$sum": "$enroll_count"}}},
    
    {"$sort": {"total_credits_taught": -1}},
    
    {"$limit": 3},
    
    {"$project": {
        "ID": "$_id",
        "name": 1,
        "dept_name": 1,
        "total_credits_taught": 1,
        "total_enrollments": 1,
        "_id": 0
    }}
])

with open("q2.csv", "w", newline='') as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(['id', 'name', 'dept_name', 'total_credits_taught', 'total_enrollments'])
    for doc in result:
        writer.writerow([doc['ID'], doc['name'], doc['dept_name'], doc['total_credits_taught'], doc['total_enrollments']])

print("CSV output generated as 'q2.csv'.")