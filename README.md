# Database Migration Assignment: SQL to MongoDB

Assignment for migrating a University database from SQL to MongoDB and implementing NoSQL queries.

## Assignment Objective

The goal of this assignment is to migrate the University database to MongoDB and implement five NoSQL queries based on the migrated database.

## Instructions

### Initial Setup
1. Join the GitHub Classroom using the provided link
2. Review the UniversityDB schema to understand its structure
3. A starter script (`i_ivanov.py`) is provided in the repository

### Migration Script
- Rename the starter script using your Innopolis email format:
  - Replace all dots (.) with underscores (_)
  - Remove everything after (and including) the "@" symbol
  - Example: `g.popov@innopolis.university` → `g_popov.py`

- Your script must:
  - Migrate the database schema to MongoDB
  - Populate the new database with data from the original SQL version
  - Ensure the MongoDB version is functionally identical to the original SQL database

### Query Implementation
- Download the zipped file from Moodle and extract your five SQL queries
- Convert each SQL query to MongoDB-compatible queries based on your newly created database structure
- Save each MongoDB query in a separate script file within the `queries` folder
- Each query script should output results to a corresponding `q*.csv` file

## Repository Structure

```
your-repo-name/
├── your_email_converted.py     # Migration script (e.g., g_popov.py)
├── queries/
│   ├── q_1.py                  # Query 1 implementation
│   ├── q_2.py                  # Query 2 implementation
│   ├── q_3.py                  # Query 3 implementation
│   ├── q_4.py                  # Query 4 implementation
│   └── q_5.py                  # Query 5 implementation
└── README.md
```

## Technical Requirements

### Database Connection
When running automatic tests, the database URL should be:
```
mongodb://mongo:27017/
```

### Naming Convention
- Migration script: `{first_letter}_{last_name}.py` (with underscores, no dots)
- Query files: `q_1.py`, `q_2.py`, `q_3.py`, `q_4.py`, `q_5.py`

### Output Format
Each query script should generate a corresponding CSV file with the query results.

## Testing

GitHub Actions will automatically test your code after each push:
- Check migration script correctness
- Verify MongoDB database structure
- Validate query results against expected output
- Review feedback and fix any reported issues

## Academic Integrity

- Each student is assigned a unique set of queries
- Plagiarism detection is enabled
- Use of language models (LLMs) is monitored
- Sharing solutions or collaboration on queries will result in penalties

## Helpful Resources

### MongoDB Documentation
- [$lookup (aggregation)](https://www.mongodb.com/docs/manual/reference/operator/aggregation/lookup/) — for joining collections
- [$unwind (aggregation)](https://www.mongodb.com/docs/manual/reference/operator/aggregation/unwind/) — for deconstructing arrays
- [$group (aggregation)](https://www.mongodb.com/docs/manual/reference/operator/aggregation/group/) — for grouping documents
- [$match (aggregation)](https://www.mongodb.com/docs/manual/reference/operator/aggregation/match/) — for filtering documents
- [$project (aggregation)](https://www.mongodb.com/docs/manual/reference/operator/aggregation/project/) — for shaping output
- [$setWindowFields (aggregation)](https://www.mongodb.com/docs/manual/reference/operator/aggregation/setWindowFields/) — for window operations

## Migration Approach

### Schema Conversion Strategy
When migrating from SQL to MongoDB, consider:
- Converting SQL tables to MongoDB collections
- Handling relationships (JOINs → $lookup or embedded documents)
- Adapting data types and constraints
- Preserving data integrity and referential consistency

### Example Migration Flow
1. Connect to source SQL database
2. Extract table schemas and data
3. Design MongoDB document structure
4. Transform data to new format
5. Insert into MongoDB collections
6. Verify data completeness and correctness

## Running Locally

```bash
# Install dependencies
pip install pymongo pandas sqlalchemy

# Run migration script
python your_email_converted.py

# Execute queries
python queries/q_1.py
python queries/q_2.py
python queries/q_3.py
python queries/q_4.py
python queries/q_5.py
```

## Notes

- Ensure MongoDB is running locally or use Docker
- Test each query individually before pushing
- Check GitHub Actions feedback for any issues
- Maintain the exact folder structure for automated testing
