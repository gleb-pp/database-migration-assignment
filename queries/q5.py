from pymongo import MongoClient
import csv
from decimal import Decimal, ROUND_HALF_UP

client = MongoClient('mongodb://mongo:27017')
# client = MongoClient("mongodb://127.0.0.1:27017/")
db = client["university_db"]

result = db.section.aggregate([
    {"$match": {"semester": "Fall", "year": 2022}},
    
    {"$lookup": {
        "from": "takes",
        "localField": "_id",
        "foreignField": "section_id",
        "as": "takes_data"
    }},
    
    {"$unwind": {
        "path": "$takes_data",
        "preserveNullAndEmptyArrays": True
    }},
    
    {"$addFields": {
        "grade_value": {
            "$switch": {
                "branches": [
                    {"case": {"$eq": ["$takes_data.grade", "A"]}, "then": 4.0},
                    {"case": {"$eq": ["$takes_data.grade", "A-"]}, "then": 3.7},
                    {"case": {"$eq": ["$takes_data.grade", "B+"]}, "then": 3.3},
                    {"case": {"$eq": ["$takes_data.grade", "B"]}, "then": 3.0},
                    {"case": {"$eq": ["$takes_data.grade", "B-"]}, "then": 2.7},
                    {"case": {"$eq": ["$takes_data.grade", "C+"]}, "then": 2.3},
                    {"case": {"$eq": ["$takes_data.grade", "C"]}, "then": 2.0},
                    {"case": {"$eq": ["$takes_data.grade", "C-"]}, "then": 1.7},
                    {"case": {"$eq": ["$takes_data.grade", "D+"]}, "then": 1.3},
                    {"case": {"$eq": ["$takes_data.grade", "D"]}, "then": 1.0},
                    {"case": {"$eq": ["$takes_data.grade", "F"]}, "then": 0.0}
                ],
                "default": None
            }
        },
        "has_student": {"$cond": [{"$ifNull": ["$takes_data", False]}, 1, 0]}
    }},
    
    {"$group": {
        "_id": "$course_id",
        "total_enrollment": {"$sum": "$has_student"},
        "sum_grade": {"$sum": "$grade_value"},
        "count_grade": {"$sum": {"$cond": [{"$ne": ["$grade_value", None]}, 1, 0]}},
        "count_A": {"$sum": {"$cond": [{"$eq": ["$takes_data.grade", "A"]}, 1, 0]}},
        "count_B": {"$sum": {"$cond": [{"$eq": ["$takes_data.grade", "B"]}, 1, 0]}},
        "count_C": {"$sum": {"$cond": [{"$eq": ["$takes_data.grade", "C"]}, 1, 0]}},
        "sections": {"$push": "$$ROOT"}
    }},
    
    {"$match": {"total_enrollment": {"$gte": 5}}},
    
    {"$lookup": {
        "from": "teaches",
        "localField": "sections._id",
        "foreignField": "section_id",
        "as": "teaching_data"
    }},
    
    {"$unwind": "$teaching_data"},

    {"$group": {
        "_id": {
            "course_id": "$_id",
            "instructor_id": "$teaching_data.instructor_id"
        },
        "instructor_enrollment": {"$sum": 1},
        "root": {"$first": "$$ROOT"}
    }},

    {"$sort": {
        "_id.course_id": 1,
        "instructor_enrollment": -1
    }},

    {"$group": {
        "_id": "$_id.course_id",
        "best_instructor_id": {"$first": "$_id.instructor_id"},
        "best_instructor_enrollment": {"$first": "$instructor_enrollment"},
        "root": {"$first": "$root"}
    }},
    
    {"$replaceRoot": {"newRoot": {"$mergeObjects": ["$root", "$$ROOT"]}}},
    
    {"$lookup": {
        "from": "course",
        "localField": "_id",
        "foreignField": "_id",
        "as": "course"
    }},

    {"$unwind": "$course"},
    
    {"$lookup": {
        "from": "department",
        "localField": "course.dept_name",
        "foreignField": "_id",
        "as": "department"
    }},
    {"$unwind": "$department"},
    
    {"$setWindowFields": {
        "partitionBy": "$department.dept_name",
        "sortBy": {"avg_grade": -1},
        "output": {
            "dept_course_rank": {"$rank": {}}
        }
    }},
    
    {"$project": {
        "dept_name": "$department.dept_name",
        "course_id": "$_id",
        "title": "$course.title",
        "total_enrollment": 1,
        "sum_grade": 1,
        "count_grade": 1,
        "count_A": 1,
        "count_B": 1,
        "count_C": 1,
        "best_instructor_id": 1,
        "best_instructor_enrollment": 1,
        "dept_course_rank": 1
    }},
    
    {"$sort": {"dept_name": 1, "dept_course_rank": 1}}
])

with open("q5.csv", "w", newline='') as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow([
        'dept_name',
        'course_id',
        'title',
        'total_enrollment',
        'avg_grade',
        'count_a',
        'count_b',
        'count_c',
        'best_instructor_id',
        'best_instructor_enrollment',
        'dept_course_rank'
    ])
    for doc in result:
        sum_grade = Decimal(str(doc.get('sum_grade', 0.0)))
        count_grade = Decimal(str(doc.get('count_grade', 1)))
        avg_grade = (sum_grade / count_grade)

        writer.writerow([
            doc.get('dept_name', 'N/A'),
            doc.get('course_id', 'N/A'),
            doc.get('title', 'N/A'),
            doc.get('total_enrollment', 0),
            format(avg_grade, '.16f'),
            doc.get('count_A', 0),
            doc.get('count_B', 0),
            doc.get('count_C', 0),
            doc.get('best_instructor_id', 'N/A'),
            doc.get('best_instructor_enrollment', 0),
            doc.get('dept_course_rank', 0)
        ])

print("CSV output generated as 'q5.csv'.")
client.close()