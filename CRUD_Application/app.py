from flask import Flask, render_template, request, redirect, url_for
import database


app=Flask(__name__)



@app.route("/")
def methodDefault():
    data=database.getPets()
    print("data returned is ",data)
    return render_template("show_pets.html",pets=data)


@app.route("/form")
def methodForm():
    return render_template("form.html")


@app.route("/submit",methods=['POST'])
def methodSubmit():
    data={"name":"","type":"","food":"","age":0,"weight":0}
    data["name"]=request.form.get("name")
    data["type"]=request.form.get("type")
    data["food"]=request.form.get("food")
    data["age"]=int(request.form.get("age"))
    data["weight"]=float(request.form.get("weight"))
    print(data)
    database.insertPet(data)
    return redirect(url_for('methodDefault'))


@app.route("/updatepetload/<id>")
def methodUpdatePetLoad(id):
    id=int(id)
    data=database.getPet(id)
    print("updated row is",data)
    return render_template("update_pet.html",pet=data)


@app.route("/updatepet",methods=["POST"])
def methodUpdatePet():
    data={"id":0,"name":"","type":"","food":"","age":0,"weight":0}
    data["id"]=request.form.get("id")
    data["name"]=request.form.get("name")
    data["type"]=request.form.get("type")
    data["food"]=request.form.get("food")
    data["age"]=int(request.form.get("age"))
    data["weight"]=float(request.form.get("weight"))
    database.updatePet(data)
    return redirect(url_for("methodDefault"))

    
    
    

@app.route("/deletepet/<id>")
def methodDeletePet(id):
    id=int(id)
    database.deletePet(id)
    return redirect(url_for("methodDefault"))




if __name__=="__main__":
    app.run(debug=True)