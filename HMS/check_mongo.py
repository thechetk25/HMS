from pymongo import MongoClient

client = MongoClient("mongodb://127.0.0.1:27017/", serverSelectionTimeoutMS=5000)

try:
    client.admin.command("ping")
    print("Connected to MongoDB!")
    print("Database:", client["HMS"].name)
except Exception as error:
    print("MongoDB connection failed:", error)
finally:
    client.close()
