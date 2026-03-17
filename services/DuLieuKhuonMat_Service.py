import sqlite3
import sys
import cv2
from pathlib import Path
from config import *

FACES_DIR = BASE_DIR / "data" / "faces"

FACES_DIR.mkdir(parents=True, exist_ok=True)

class FaceDataService:

    @staticmethod
    def get_all_persons():

        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
        SELECT 
            person_id,
            name,
            department,
            face_image,
            updated_at
        FROM persons
        ORDER BY person_id DESC
        """)

        rows = cursor.fetchall()

        persons = []

        for r in rows:
            persons.append({
                "person_id": r["person_id"],
                "name": r["name"],
                "department": r["department"],
                "face_image": r["face_image"],
                "updated_at": r["updated_at"],
                "status": "Đã đăng ký",
                "vectors": 1
            })

        conn.close()

        return persons

    # =========================
    # TÌM KIẾM NGƯỜI DÙNG
    # =========================
    @staticmethod
    def search_person(keyword, department):

        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        query = """
        SELECT 
            person_id,
            name,
            department,
            face_image,
            updated_at
        FROM persons
        WHERE 1=1
        """

        params = []

        if keyword:
            query += " AND (person_id LIKE ? OR name LIKE ?)"
            params.append(f"%{keyword}%")
            params.append(f"%{keyword}%")

        if department and department != "Tất cả":
            query += " AND department = ?"
            params.append(department)

        query += " ORDER BY person_id DESC"

        cursor.execute(query, params)

        rows = cursor.fetchall()

        persons = []

        for r in rows:
            persons.append({
                "person_id": r["person_id"],
                "name": r["name"],
                "department": r["department"],
                "face_image": r["face_image"],
                "updated_at": r["updated_at"],
                "status": "Đã đăng ký",
                "vectors": 1
            })

        conn.close()

        return persons


    @staticmethod
    def save_face_image(person_id, face_img):
        print("SAVE FACE IMAGE:", person_id)

        FACES_DIR.mkdir(parents=True, exist_ok=True)

        img_path = FACES_DIR / f"{person_id}.jpg"
        cv2.imwrite(str(img_path), face_img)

        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "UPDATE persons SET face_image=? WHERE person_id=?",
            (str(img_path), person_id)
        )
        conn.commit()
        conn.close()


    @staticmethod
    def delete_person(person_id):

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM face_embeddings WHERE person_id=?",
            (person_id,)
        )

        cursor.execute(
            "DELETE FROM persons WHERE person_id=?",
            (person_id,)
        )

        conn.commit()
        conn.close()