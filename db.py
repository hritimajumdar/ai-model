import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

mongo_uri = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
mongo_db_name = os.getenv('MONGO_DB_NAME', 'question_app')
client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
db = client[mongo_db_name]
questions_collection = db['questions']
