from flask import Flask, render_template, request, redirect, url_for
from bson import ObjectId
import database


app = Flask(__name__)


def error_page(message, status=400):
    return message, status, {"Content-Type": "text/plain; charset=utf-8"}

@app.route("/", methods=["GET"]) 
@app.route("/list", methods=["GET"])
def get_list():
    try:
        owners = database.get_owners()
        pets = database.get_pets()
        for pet in pets:   
            pet["owner_name"] = "<Unknown>"
            for owner in owners:
                if owner["id"] == pet["owner_id"]:
                    pet["owner_name"] = owner["name"]
        return render_template("list.html", pets=pets, owners=owners)
    except Exception as e:
        return error_page(f"Database error while listing pets: {e}", 500)        


@app.route("/create", methods=["GET"])
def get_create():
    try:
        owners = database.get_owners()
        return render_template("create.html", owners=owners)     
    except Exception as e:
        return error_page(f"Database error while loading owners: {e}", 500)


@app.route("/create", methods=["POST"])
def post_create():
    data = dict(request.form)
    pet_name= (data.get("name") or "").strip()
    pet_type = (data.get("type") or "").strip()
    pet_age= (data.get("age") or "").strip()
    if pet_name == "":
        return error_page("Error: pet name is required.", 400)
    if pet_type == "":
        return error_page("Error: pet type is required.", 400)
    if pet_age == "":
        data['age']=0
    owner_id = (data.get("owner_id") or "").strip()
    if owner_id == "":
        return error_page("Error: You must select an owner for the pet.", 400)
    if not ObjectId.is_valid(owner_id):
        return error_page("Error: owner_id must be a valid ObjectId.", 400)

    try:
        database.create_pet(data)
        return redirect(url_for("get_list"))
    except ValueError as e:
        return error_page(f"Bad input creating pet: {e}", 400)
    except Exception as e:
        return error_page(f"Unexpected error creating pet: {e}", 500)

@app.route("/delete/<id>", methods=["GET"])
def get_delete(id):
    try:
        if not ObjectId.is_valid(id):
            raise ValueError()
    except ValueError:
        return error_page("Error: pet id must be a valid ObjectId.", 400)

    try:
        database.delete_pet(id)
        return redirect(url_for("get_list"))
    except ValueError as e:
        return error_page(f"Constraint error deleting pet: {e}", 400)
    except Exception as e:
        return error_page(f"Unexpected error deleting pet: {e}", 500)


@app.route("/update/<id>", methods=["GET"])
def get_update(id):
    try:
        if not ObjectId.is_valid(id):
            raise ValueError()
    except ValueError:
        return error_page("Error: pet id must be a valid ObjectId.", 400)

    try:
        data = database.get_pet(id)
        if data is None:
            return error_page("Error: pet not found.", 404)
        owners = database.get_owners()
        return render_template("update.html", data=data, owners=owners)
    except AssertionError:
        return error_page("Error: pet not found.", 404)
    except Exception as e:
        return error_page(f"Database error loading pet for update: {e}", 500)


@app.route("/update/<id>", methods=["POST"])
def post_update(id):
    try:
        if not ObjectId.is_valid(id):
            raise ValueError()
    except ValueError:
        return error_page("Error: pet id must be a valid ObjectId.", 400)

    data = dict(request.form)

    owner_id = (data.get("owner_id") or "").strip()
    if owner_id == "":
        return error_page("Error: You must select an owner for the pet.", 400)
    if not ObjectId.is_valid(owner_id):
        return error_page("Error: owner_id must be a valid ObjectId.", 400)

    try:
        database.update_pet(id, data)
        return redirect(url_for("get_list"))
    except ValueError as e:
        return error_page(f"Bad input updating pet: {e}", 400)
    except Exception as e:
        return error_page(f"Unexpected error updating pet: {e}", 500)

@app.route("/owners", methods=["GET"])
def get_owners_list():
    try:
        owners = database.get_owners()
        return render_template("owner_list.html", owners=owners)
    except Exception as e:
        return error_page(f"Database error while listing owners: {e}", 500)


@app.route("/owner/create", methods=["GET"])
def get_owner_create():
    return render_template("owner_create.html")


@app.route("/owner/create", methods=["POST"])
def post_owner_create():
    data = dict(request.form)
    name = (data.get("name") or "").strip()
    if name == "":
        return error_page("Error: owner name is required.", 400)

    try:
        database.create_owner(data)
        return redirect(url_for("get_owners_list"))
    except Exception as e:
        return error_page(f"Unexpected error creating owner: {e}", 500)


@app.route("/owner/delete/<id>", methods=["GET"])
def get_owner_delete(id):
    try:
        if not ObjectId.is_valid(id):
            raise ValueError()
    except ValueError:
        return error_page("Error: owner id must be a valid ObjectId.", 400)

    try:
        database.delete_owner(id)
        return redirect(url_for("get_owners_list"))
    except ValueError as e:
        return error_page(
            "Error: Cannot delete this owner because they have pets. "
            "Please delete their pets first.\n"
            f"(details: {e})",
            400,
        )
    except Exception as e:
        return error_page(f"Unexpected error deleting owner: {e}", 500)


@app.route("/owner/update/<id>", methods=["GET"])
def get_owner_update(id):
    try:
        if not ObjectId.is_valid(id):
            raise ValueError()
    except ValueError:
        return error_page("Error: owner id must be a valid ObjectId.", 400)

    try:
        data = database.get_owner(id)
        if data is None:
            return error_page("Error: owner not found.", 404)
        return render_template("owner_update.html", data=data)
    except AssertionError:
        return error_page("Error: owner not found.", 404)
    except Exception as e:
        return error_page(f"Database error loading owner for update: {e}", 500)


@app.route("/owner/update/<id>", methods=["POST"])
def post_owner_update(id):
    try:
        if not ObjectId.is_valid(id):
            raise ValueError()
    except ValueError:
        return error_page("Error: owner id must be a valid ObjectId.", 400)

    data = dict(request.form)
    name = (data.get("name") or "").strip()
    if name == "":
        return error_page("Error: owner name is required.", 400)

    try:
        database.update_owner(id, data)
        return redirect(url_for("get_owners_list"))
    except Exception as e:
        return error_page(f"Unexpected error updating owner: {e}", 500)


@app.route("/health", methods=["GET"])
def health():
    try:
        database.get_owners()
        return error_page("ok", 200)
    except Exception as e:
        return error_page(f"Error checking health: {e}", 500)