from pymongo import MongoClient
import csv

# client = MongoClient('mongodb://mongo:27017')
client = MongoClient("mongodb://127.0.0.1:27017/")
db = client["university_db"]

result = db.course.aggregate([

    # FILTER (courses WHERE prerequisites IS NOT NULL AND ARRAY_LENGTH(prerequisites) > 0)
    {"$match": {
        "prerequisites": {"$exists": True},
        "prerequisites.0": {"$exists": True}
    }},

    # lookup for sections for Spring 2022
    {"$lookup": {
        "from": "section",
        "let": {"course_id": "$_id"},
        "pipeline": [
            {"$match": {
                "$expr": {"$and": [
                    {"$eq": ["$course_id", "$$course_id"]},
                    {"$eq": ["$semester", "Spring"]},
                    {"$eq": ["$year", 2022]}
                ]}
            }},
            {"$lookup": {
                "from": "takes",
                "localField": "_id",
                "foreignField": "section_id",
                "as": "enrollments"
            }},
            {"$project": {"enrollments_count": {"$size": "$enrollments"}}}
        ],
        "as": "sections"
    }},

    # sum the total number of students
    {"$addFields": {"total_enrollment": {"$sum": "$sections.enrollments_count"}}},

    # LOOKUP department
    {"$lookup": {"from": "department", "localField": "dept_name", "foreignField": "_id", "as": "department"}},

    # UNWIND department
    {"$unwind": "$department"},

    # combinint prerequisites in one string
    {"$addFields": {
        "prerequisites": {
            "$reduce": {
                "input": "$prerequisites",
                "initialValue": "",
                "in": {
                    "$cond": [
                        {"$eq": ["$$value", ""]},
                        "$$this",
                        {"$concat": ["$$value", ", ", "$$this"]}
                    ]
                }
            }
        },
        "total_enrollment": {"$ifNull": ["$total_enrollment", 0]}
    }},

    # sorting
    {"$sort": {"dept_name": 1, "course_id": 1}}
])

with open("q3.csv", "w", newline='') as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(['dept_name', 'course_id', 'title', 'prerequisites', 'total_enrollment'])
    for doc in result:
        writer.writerow([doc['dept_name'], doc['course_id'], doc['title'], doc['prerequisites'], doc['total_enrollment']])

print("CSV output generated as 'q3.csv'.")