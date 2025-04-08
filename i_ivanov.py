import pymongo

MONGO_URI = "mongodb://mongo:27017/"
DB_NAME = "university_db"

client = pymongo.MongoClient(MONGO_URI)
db = client[DB_NAME]

# TODO: Initialize a database equivalent to UniversityDB

print("Connection closed.")
