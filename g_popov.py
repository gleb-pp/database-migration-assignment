from pymongo import MongoClient

# client = MongoClient('mongodb://mongo:27017')
client = MongoClient("mongodb://127.0.0.1:27017/")
db = client["university_db"]

# dropping existing collections
for col in ["classroom", "department", "course", "instructor", "section", "teaches", "student", "takes", "advisor", "time_slot", "prereq"]:
    db[col].drop()

# defining table columns
table_columns = {
    'classroom': ['building', 'room_number', 'capacity'],
    'department': ['dept_name', 'building', 'budget'],
    'course': ['course_id', 'title', 'dept_name', 'credits'],
    'instructor': ['ID', 'name', 'dept_name', 'salary'],
    'section': ['course_id', 'sec_id', 'semester', 'year', 'building', 'room_number', 'time_slot_id'],
    'teaches': ['ID', 'course_id', 'sec_id', 'semester', 'year'],
    'student': ['ID', 'name', 'dept_name', 'tot_cred'],
    'takes': ['ID', 'course_id', 'sec_id', 'semester', 'year', 'grade'],
    'advisor': ['s_ID', 'i_ID'],
    'time_slot': ['time_slot_id', 'day', 'start_hr', 'start_min', 'end_hr', 'end_min'],
    'prereq': ['course_id', 'prereq_id']
}

prereq = []

# read and process dump.sql
with open('UniversityDB/Dump.sql', 'r') as f:
    for line in f:
        if line[:11] == 'insert into':

            # extracting table name and values
            table = line[12:line.find('values') - 1]
            values = [elem if elem != 'null' else None for elem in line[line.find('values')+9:-3].replace("'", '').split(", ")]
            columns = table_columns[table]
            doc = {columns[i]: values[i] for i in range(len(columns))}

            # inserting doc into MongoDB
            if table == 'classroom':
                doc['_id'] = doc['building'] + "_" + doc['room_number']
                doc['capacity'] = int(doc['capacity'])
                db.classroom.insert_one(doc)
            elif table == 'department':
                doc['_id'] = doc['dept_name']
                doc['budget'] = float(doc['budget'])
                db.department.insert_one(doc)
            elif table == 'course':
                doc['_id'] = doc['course_id']
                doc['credits'] = int(doc['credits'])
                db.course.insert_one(doc)
            elif table == 'instructor':
                doc['_id'] = doc['ID']
                doc['salary'] = float(doc['salary'])
                db.instructor.insert_one(doc)
            elif table == 'section':
                doc['_id'] = doc['course_id'] + "_" + doc['sec_id'] + "_" + doc['semester'] + "_" + doc['year']
                doc['year'] = int(doc['year'])
                doc['classroom_id'] = doc['building'] + "_" + doc['room_number']  # foreign key to classroom
                db.section.insert_one(doc)
            elif table == 'teaches':
                teaches_doc = {'instructor_id': doc['ID'], 'section_id': doc['course_id'] + "_" + doc['sec_id'] + "_" + doc['semester'] + "_" + doc['year']}
                db.teaches.insert_one(teaches_doc)
            elif table == 'student':
                doc['_id'] = doc['ID']
                doc['tot_cred'] = int(doc['tot_cred'])
                db.student.insert_one(doc)
            elif table == 'takes':
                takes_doc = {'student_id': doc['ID'], 'section_id': doc['course_id'] + "_" + doc['sec_id'] + "_" + doc['semester'] + "_" + doc['year'], 'grade': doc['grade']}
                db.takes.insert_one(takes_doc)
            elif table == 'advisor':
                advisor_doc = {'_id': doc['s_ID'], 'student_id': doc['s_ID'], 'instructor_id': doc['i_ID']}
                db.advisor.insert_one(advisor_doc)
            elif table == 'time_slot':
                doc['_id'] = doc['time_slot_id'] + "_" + doc['day'] + "_" + doc['start_hr'] + "_" + doc['start_min']
                doc['start_hr'] = int(doc['start_hr'])
                doc['start_min'] = int(doc['start_min'])
                doc['end_hr'] = int(doc['end_hr'])
                doc['end_min'] = int(doc['end_min'])
                db.time_slot.insert_one(doc)

            # dealing with prerequisites
            elif table == 'prereq':
                prereq.append((doc['course_id'], doc['prereq_id']))

# update course documents with prerequisitess
for course_id, prereq_id in prereq:
    db.course.update_one({'_id': course_id}, {'$push': {'prerequisites': prereq_id}})

# closing the connection
client.close()
print("Connection closed.")