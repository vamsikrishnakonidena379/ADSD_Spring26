import sqlite3

def getPets():
    conn=sqlite3.connect("pets.db")
    cursor=conn.cursor()
    cursor.execute("select * from animal")
    data=cursor.fetchall()
    conn.close()
    return data


def getPet(id):
    conn=sqlite3.connect("pets.db")
    cursor=conn.cursor()
    cursor.execute("select * from animal where id=?",(id,))
    data=cursor.fetchone()
    conn.close()
    return data


def insertPet(data):
    conn=sqlite3.connect("pets.db")
    cursor=conn.cursor()
    cursor.execute("insert into animal(name,type,food,age,weight) values(?,?,?,?,?)",
    (data["name"],data["type"],data["food"],data["age"],data["weight"]))
    conn.commit()
    conn.close()


def updatePet(data):
    conn=sqlite3.connect("pets.db")
    cursor=conn.cursor()
    cursor.execute("update animal set name=?, type=?, food=?, age=?, weight=? where id=?",
    (data["name"],data["type"],data["food"],data["age"],data["weight"],data["id"]))
    conn.commit()
    conn.close()


def deletePet(id):
    conn=sqlite3.connect("pets.db")
    cursor=conn.cursor()
    cursor.execute("delete from animal where id=?",(id,))
    conn.commit()
    conn.close()