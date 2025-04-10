from pymongo import MongoClient
from csv import writer

client = MongoClient('mongodb://mongo:27017')
# client = MongoClient("mongodb://127.0.0.1:27017/")
db = client["university_db"]

result = db.section.aggregate([
    # FILTER (WHERE s.semester = 'Spring' AND s.year = 2022)
    {"$match": {"semester": "Spring", "year": 2022}},

    # LOOKUP course
    {"$lookup": {"from": "course", "localField": "course_id", "foreignField": "_id", "as": "course"}},

    # UNWIND course (flatten the array)
    {"$unwind": "$course"},

    # LOOKUP takes
    {"$lookup": {"from": "takes", "localField": "_id", "foreignField": "section_id", "as": "takes"}},

    # count the number of enrollments
    {"$addFields": {"enrollment_count": {"$size": "$takes"}}},

    # GROUP by dept_name
    {"$group": {"_id": "$course.dept_name", "total_enrolled_credits": {"$sum": {"$multiply": ["$course.credits", "$enrollment_count"]} }}},
    
    # PROJECT the result
    {"$project": {"dept_name": "$_id", "total_enrolled_credits": 1, "_id": 0}}
])

with open("q1.csv", "w", newline='') as csvfile:
    writer = writer(csvfile)
    writer.writerow(['dept_name', 'total_enrolled_credits'])
    for doc in result:
        writer.writerow([doc['dept_name'], doc['total_enrolled_credits']])

print("CSV output generated as 'q1.csv'.")