from pymongo import MongoClient
import csv

# Connect to the local MongoDB instance
client = MongoClient('mongodb://mongo:27017')
db = client['university_db']

# TODO: Make a query equivalent to q3.sql

# TODO: Write output to q3.csv
with open("q3.csv", "w", newline='\n') as csvfile:
    pass

print("CSV output generated as 'q3.csv'.")

