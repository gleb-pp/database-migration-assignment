from pymongo import MongoClient
import csv

client = MongoClient('mongodb://mongo:27017')
# client = MongoClient("mongodb://127.0.0.1:27017/")
db = client["university_db"]

result = db.section.aggregate([
    # FILTER (WHERE s.semester = 'Fall' AND s.year = 2022)
    {"$match": {"semester": "Fall", "year": 2022}},
    
    # LOOKUP course
    {"$lookup": {
        "from": "course",
        "localField": "course_id",
        "foreignField": "_id",
        "as": "course"
    }},
    {"$unwind": "$course"},
    
    # LOOKUP takes
    {"$lookup": {
        "from": "takes",
        "localField": "_id",
        "foreignField": "section_id",
        "as": "takes"
    }},
    
    # LOOKUP teaches
    {"$lookup": {
        "from": "teaches",
        "localField": "_id",
        "foreignField": "section_id",
        "as": "teaches"
    }},

    # UNWIND teaches
    {"$unwind": "$teaches"},
    
    # calculate enrollment and A grades
    {"$addFields": {
        "total_enrollment": {"$size": "$takes"},
        "count_a": {
            "$size": {
                "$filter": {
                    "input": "$takes",
                    "as": "t",
                    "cond": {"$eq": ["$$t.grade", "A"]}
                }
            }
        },
        "instructor_id": "$teaches.instructor_id"
    }},
    
    # group by course to aggregate metrics
    {"$group": {
        "_id": "$course._id",
        "dept_name": {"$first": "$course.dept_name"},
        "title": {"$first": "$course.title"},
        "total_enrollment": {"$sum": "$total_enrollment"},
        "count_a": {"$sum": "$count_a"},
        "instructors": {"$push": "$instructor_id"}
    }},
    
    # rank courses within departments
    {"$setWindowFields": {
        "partitionBy": "$dept_name",
        "sortBy": {"total_enrollment": -1},
        "output": {"dept_rank": {"$rank": {}}}
    }},
    
    # filter out courses with zero enrollment
    {"$match": {"total_enrollment": {"$gt": 0}}},
    
    # calculate section counts per instructor per course
    {"$unwind": "$instructors"},
    {"$group": {
        "_id": {
            "course_id": "$_id",
            "instructor_id": "$instructors"
        },
        "dept_name": {"$first": "$dept_name"},
        "title": {"$first": "$title"},
        "total_enrollment": {"$first": "$total_enrollment"},
        "count_a": {"$first": "$count_a"},
        "dept_rank": {"$first": "$dept_rank"},
        "section_enrollment": {"$sum": 1}
    }},
    
    # select top instructor per course
    {"$sort": {"_id.course_id": 1, "section_enrollment": -1}},
    {"$group": {
        "_id": "$_id.course_id",
        "dept_name": {"$first": "$dept_name"},
        "title": {"$first": "$title"},
        "total_enrollment": {"$first": "$total_enrollment"},
        "count_a": {"$first": "$count_a"},
        "dept_rank": {"$first": "$dept_rank"},
        "instructor_id": {"$first": "$_id.instructor_id"}
    }},
    
    # final sorting
    {"$sort": {"dept_name": 1, "dept_rank": 1}},

    # PROJECT the result
    {"$project": {
        "_id": 0,
        "dept_name": 1,
        "course_id": "$_id",
        "title": 1,
        "total_enrollment": 1,
        "count_a": 1,
        "dept_rank": 1,
        "instructor_id": 1
    }}
])

with open("q4.csv", "w", newline='') as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(['dept_name', 'course_id', 'title', 'total_enrollment', 'count_a', 'dept_rank', 'instructor_id'])
    for doc in result:
        writer.writerow([doc['dept_name'], doc['course_id'], doc['title'], doc['total_enrollment'], doc['count_a'], doc['dept_rank'], doc.get('instructor_id', None)])

print("CSV output generated as 'q4.csv'.")
client.close()