from pymongo import MongoClient
import csv

client = MongoClient('mongodb://mongo:27017')
# client = MongoClient("mongodb://127.0.0.1:27017/")
db = client["university_db"]

result = db.section.aggregate([
    # FILETR (fall 2022)
    {"$match": {"semester": "Fall", "year": 2022}},

    # LOOKUP takes
    {"$lookup": {"from": "takes", "localField": "_id", "foreignField": "section_id", "as": "takes_data"}},

    # UNWIND takes_data
    {"$unwind": {
        "path": "$takes_data",
        "preserveNullAndEmptyArrays": True
    }},

    # process grades
    {"$addFields": {
        "grade_value": {
            "$switch": {
                "branches": [
                    {"case": {"$eq": ["$takes_data.grade", "A"]}, "then": 4.0},
                    {"$eq": ["$takes_data.grade", "A-"], "then": 3.7},
                    {"$eq": ["$takes_data.grade", "B+"], "then": 3.3},
                    {"$eq": ["$takes_data.grade", "B"], "then": 3.0},
                    {"$eq": ["$takes_data.grade", "B-"], "then": 2.7},
                    {"$eq": ["$takes_data.grade", "C+"], "then": 2.3},
                    {"$eq": ["$takes_data.grade", "C"], "then": 2.0},
                    {"$eq": ["$takes_data.grade", "C-"], "then": 1.7},
                    {"$eq": ["$takes_data.grade", "D+"], "then": 1.3},
                    {"$eq": ["$takes_data.grade", "D"], "then": 1.0},
                    {"$eq": ["$takes_data.grade", "F"], "then": 0.0}
                ],
                "default": None
            }
        }
    }},

    # LOOKUP teaches
    {"$lookup": {
        "from": "teaches",
        "localField": "_id",
        "foreignField": "section_id",
        "as": "teaching_info"
    }},

    # UNWIND teaching_info
    {"$unwind": "$teaching_info"},

    # group to count instructor enrollments
    {"$group": {
        "_id": {
            "course_id": "$course_id",
            "instructor_id": "$teaching_info.instructor_id"
        },
        "instructor_enrollment": {"$sum": 1},
        "root": {"$first": "$$ROOT"}
    }},

    # sorting
    {"$sort": {
        "_id.course_id": 1,
        "instructor_enrollment": -1
    }},

    # get the best instructor for each course
    {"$group": {
        "_id": "$_id.course_id",
        "best_instructor_id": {"$first": "$_id.instructor_id"},
        "best_instructor_enrollment": {"$first": "$instructor_enrollment"},
        "root": {"$first": "$root"}
    }},

    # Now proceed to course_summary
    {"$group": {
        "_id": "$_id",
        "total_enrollment": {"$sum": 1},
        "avg_grade": {"$avg": "$root.grade_value"},
        "count_A": {"$sum": {"$cond": [{"$eq": ["$root.takes_data.grade", "A"]}, 1, 0]}},
        "count_B": {"$sum": {"$cond": [{"$eq": ["$root.takes_data.grade", "B"]}, 1, 0]}},
        "count_C": {"$sum": {"$cond": [{"$eq": ["$root.takes_data.grade", "C"]}, 1, 0]}}
    }},

    # FILTER (courses with enrollment >=5)
    {"$match": {"total_enrollment": {"$gte": 5}}},

    # LOOKUP course
    {"$lookup": {
        "from": "course",
        "localField": "_id",
        "foreignField": "_id",
        "as": "course"
    }},

    # UNWIND course
    {"$unwind": "$course"},

    # LOOKUP department info
    {"$lookup": {
        "from": "department",
        "localField": "course.dept_name",
        "foreignField": "_id",
        "as": "department"
    }},

    # UNWIND department info
    {"$unwind": "$department"},

    # rank courses within departments
    {"$setWindowFields": {
        "partitionBy": "$department.dept_name",
        "sortBy": {"avg_grade": -1},
        "output": {
            "dept_course_rank": {"$rank": {}}
        }
    }},

    # PROJECT the results
    {"$project": {
        "dept_name": "$department.dept_name",
        "course_id": "$_id",
        "title": "$course.title",
        "total_enrollment": 1,
        "avg_grade": {"$round": ["$avg_grade", 2]},
        "count_A": 1,
        "count_B": 1,
        "count_C": 1,
        "best_instructor_id": "$best_instructor_id",
        "best_instructor_enrollment": "$best_instructor_enrollment",
        "dept_course_rank": 1
    }},

    # sorting
    {"$sort": {"dept_name": 1,"dept_course_rank": 1}}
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
        writer.writerow([
            doc.get('dept_name', 'N/A'),
            doc.get('course_id', 'N/A'),
            doc.get('title', 'N/A'),
            doc.get('total_enrollment', 0),
            doc.get('avg_grade', 0.0),
            doc.get('count_A', 0),
            doc.get('count_B', 0),
            doc.get('count_C', 0),
            doc.get('best_instructor_id', 'N/A'),
            doc.get('best_instructor_enrollment', 0),
            doc.get('dept_course_rank', 0)
        ])

print("CSV output generated as 'q5.csv'.")
client.close()