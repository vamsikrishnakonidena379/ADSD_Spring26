import os
import urllib.parse

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from pymongo import MongoClient
from bson import ObjectId

username = os.getenv("ATLAS_USER")
password = os.getenv("ATLAS_PASS")
cluster = os.getenv("ATLAS_CLUSTER", "cluster0.swcotd9.mongodb.net")
dbname = os.getenv("ATLAS_DBNAME", "ADSD")

if not username or not password:
    raise EnvironmentError(
        "Missing Atlas credentials: set ATLAS_USER and ATLAS_PASS as environment variables."
    )

username = urllib.parse.quote_plus(username)
password = urllib.parse.quote_plus(password)
uri = (
    f"mongodb+srv://{username}:{password}@{cluster}/{dbname}"
    "?retryWrites=true&w=majority"
)
client = MongoClient(uri)
db = client[dbname]
pets_collection = db["pets"]
owners_collection = db["owners"]

def create_pet(data):
    owner_id = data.get("owner_id")
    if owner_id:
        owner_id = ObjectId(owner_id)
    pets_collection.insert_one({
        "name": data.get("name"),
        "type": data.get("type"),
        "age": int(data.get("age", 0)),
        "owner_id": owner_id
    })

def get_pets():
    pets = list(pets_collection.find({}))
    for pet in pets:
        pet["id"] = str(pet["_id"])
        del pet["_id"]
        if pet.get("owner_id"):
            pet["owner_id"] = str(pet["owner_id"])
    return pets

def get_pet(pet_id):
    try:
        pet = pets_collection.find_one({"_id": ObjectId(pet_id)})
        if pet:
            pet["id"] = str(pet["_id"])
            del pet["_id"]
            if pet.get("owner_id"):
                pet["owner_id"] = str(pet["owner_id"])
            return pet
    except:
        pass
    return None

def update_pet(pet_id, data):
    owner_id = data.get("owner_id")
    if owner_id:
        owner_id = ObjectId(owner_id)
    pets_collection.update_one(
        {"_id": ObjectId(pet_id)},
        {"$set": {
            "name": data.get("name"),
            "type": data.get("type"),
            "age": int(data.get("age", 0)),
            "owner_id": owner_id
        }}
    )

def delete_pet(pet_id):
    pets_collection.delete_one({"_id": ObjectId(pet_id)})

def create_owner(data):
    owners_collection.insert_one({
        "name": data.get("name"),
        "city": data.get("city"),
        "type_of_home": data.get("type_of_home")
    })

def get_owners():
    owners = list(owners_collection.find({}))
    for owner in owners:
        owner["id"] = str(owner["_id"])
        del owner["_id"]
    return owners

def get_owner(owner_id):
    try:
        owner = owners_collection.find_one({"_id": ObjectId(owner_id)})
        if owner:
            owner["id"] = str(owner["_id"])
            del owner["_id"]
            return owner
    except:
        pass
    return None

def update_owner(owner_id, data):
    owners_collection.update_one(
        {"_id": ObjectId(owner_id)},
        {"$set": {
            "name": data.get("name"),
            "city": data.get("city"),
            "type_of_home": data.get("type_of_home")
        }}
    )

def delete_owner(owner_id):
    count = pets_collection.count_documents({"owner_id": ObjectId(owner_id)})
    if count > 0:
        raise ValueError("Cannot delete owner with pets")
    owners_collection.delete_one({"_id": ObjectId(owner_id)})



def create_indexes():
    owners_collection.create_index("name");
    pets_collection.create_index("name");
    pets_collection.create_index("type");
    pets_collection.create_index("owner_id")


create_indexes()