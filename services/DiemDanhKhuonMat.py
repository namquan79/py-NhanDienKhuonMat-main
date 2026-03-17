import cv2
import sys
import pickle
import sqlite3
import numpy as np
import tkinter as tk
from tkinter import ttk, messagebox
from time import time
from pathlib import Path
from datetime import datetime
from PIL import Image, ImageTk
from insightface.app import FaceAnalysis
from services.DuLieuKhuonMat_Service import FaceDataService
from utils.TextCamera import put_vietnamese_text
from config import *

# ===== CẤU HÌNH =====
DET_SIZE = (320, 320)
TH = 0.60
COOLDOWN_SEC = 30

# ===== BIẾN TOÀN CỤC =====
last_mark_time = {}
attendance_list = []


class AttendanceGUI:
    def __init__(self, meeting_id):
        self.meeting_id = meeting_id
        self.root = tk.Tk()
        self.meeting_title = self.get_meeting_title()
        self.root.title(f"Điểm danh cuộc họp: {self.meeting_title} ({self.meeting_id})")
        self.root.state("zoomed")
        self.root.configure(bg="#eef2f7")

        self.camera_running = True

        # Load danh sách người tham gia
        self.people = self.load_people()
        if not self.people:
            messagebox.showerror(
                "Lỗi",
                f"Cuộc họp {self.meeting_id} không có người tham gia hoặc chưa đăng ký khuôn mặt."
            )
            self.root.destroy()
            return

        # Khởi tạo face analysis
        self.face_app = FaceAnalysis(name="buffalo_l")
        self.face_app.prepare(ctx_id=0, det_size=DET_SIZE)

        # Mở camera
        self.cap = open_camera()
        if not self.cap or not self.cap.isOpened():
            messagebox.showerror("Lỗi", "Không mở được camera")
            self.root.destroy()
            return

        self.build_ui()
        self.update_camera()
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

    def get_meeting_title(self):
        conn = sqlite3.connect(str(DB_PATH))
        try:
            row = conn.execute("SELECT title FROM meetings WHERE meeting_id=?", (self.meeting_id,)).fetchone()
            return row[0] if row else self.meeting_id
        finally:
            conn.close()

    def load_people(self):
        conn = sqlite3.connect(str(DB_PATH))
        try:
            rows = conn.execute("""
                SELECT p.person_id, p.name, p.department, p.face_image, fe.embedding
                FROM meeting_attendees ma
                JOIN persons p ON p.person_id = ma.person_id
                JOIN face_embeddings fe ON fe.person_id = p.person_id
                WHERE ma.meeting_id = ?
            """, (self.meeting_id,)).fetchall()

            people = []
            for person_id, name, dept, face_img, emb_blob in rows:
                emb = pickle.loads(emb_blob)
                emb = np.asarray(emb, dtype=np.float32)
                people.append({
                    "person_id": str(person_id),
                    "name": str(name),
                    "department": str(dept) if dept else "",
                    "face_image": face_img,
                    "emb": emb,
                })
            return people
        finally:
            conn.close()

    def build_ui(self):
        # Header
        header = tk.Frame(self.root, bg="#164c7e", height=78)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text=f"ĐIỂM DANH CUỘC HỌP: {self.meeting_title}",
            font=("Arial", 20, "bold"),
            fg="white",
            bg="#164c7e"
        ).pack(expand=True)

        # Main container
        main = tk.Frame(self.root, bg="#eef2f7")
        main.pack(fill="both", expand=True, padx=10, pady=10)

        # Left panel: Camera
        self.left_panel = tk.Frame(main, bg="black", width=900)
        self.left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self.camera_label = tk.Label(self.left_panel, bg="black")
        self.camera_label.pack(fill="both", expand=True)

        # Right panel: Attendance list
        self.right_panel = tk.Frame(main, bg="white", width=450, relief="solid", bd=1)
        self.right_panel.pack(side="right", fill="y")
        self.right_panel.pack_propagate(False)

        tk.Label(
            self.right_panel,
            text="DANH SÁCH ĐÃ ĐIỂM DANH",
            font=("Arial", 16, "bold"),
            bg="#164c7e",
            fg="white",
            pady=10
        ).pack(fill="x")

        list_frame = tk.Frame(self.right_panel, bg="white")
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.canvas = tk.Canvas(list_frame, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg="white")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def on_mousewheel(event):
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        self.canvas.bind_all("<MouseWheel>", on_mousewheel)

        stats_frame = tk.Frame(self.right_panel, bg="#f0f0f0", height=60)
        stats_frame.pack(fill="x", side="bottom")
        stats_frame.pack_propagate(False)
        self.stats_label = tk.Label(
            stats_frame,
            text="Đã điểm danh: 0 người",
            font=("Arial", 12, "bold"),
            bg="#f0f0f0",
            fg="#164c7e"
        )
        self.stats_label.pack(expand=True)

    def add_attendance_item(self, person):
        frame = tk.Frame(self.scrollable_frame, bg="white", relief="solid", bd=1)
        frame.pack(fill="x", pady=5)

        item_frame = tk.Frame(frame, bg="white")
        item_frame.pack(fill="x", padx=10, pady=10)

        img_frame = tk.Frame(item_frame, bg="#e0e0e0", width=60, height=60)
        img_frame.pack(side="left", padx=(0, 10))
        img_frame.pack_propagate(False)

        if person.get("face_image") and Path(person["face_image"]).exists():
            img = Image.open(person["face_image"])
            img = img.resize((60, 60), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            img_label = tk.Label(img_frame, image=photo, bg="#e0e0e0")
            img_label.image = photo
        else:
            img_label = tk.Label(img_frame, text="📷", font=("Arial", 24), bg="#e0e0e0", fg="#666")
        img_label.pack(expand=True, fill="both")

        info_frame = tk.Frame(item_frame, bg="white")
        info_frame.pack(side="left", fill="both", expand=True)

        tk.Label(info_frame, text=person["name"], font=("Arial", 12, "bold"), bg="white", anchor="w").pack(fill="x")
        tk.Label(info_frame, text=f"ID: {person['person_id']}", font=("Arial", 10), bg="white", fg="#666", anchor="w").pack(fill="x")
        if person.get("department"):
            tk.Label(info_frame, text=f"Phòng: {person['department']}", font=("Arial", 10), bg="white", fg="#666", anchor="w").pack(fill="x")
        tk.Label(info_frame, text=f"⏰ {datetime.now().strftime('%H:%M:%S')}", font=("Arial", 10, "bold"), bg="white", fg="#28a745", anchor="w").pack(fill="x", pady=(2, 0))

        frame.update()

    def mark_attendance(self, person):
        mark_sqlite(self.meeting_id, person["person_id"], 1.0)
        print(f"[{datetime.now()}] Đã điểm danh: {person['name']} (ID: {person['person_id']})")
        if person["person_id"] not in [p["person_id"] for p in attendance_list]:
            attendance_list.append(person)
            self.add_attendance_item(person)
            self.stats_label.config(text=f"Đã điểm danh: {len(attendance_list)} người")
            self.canvas.yview_moveto(1.0)

    def update_camera(self):
        if not self.camera_running:
            return

        ret, frame = self.cap.read()
        if ret:
            faces = self.face_app.get(frame)
            for face in faces:
                x1, y1, x2, y2 = face.bbox.astype(int)
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(frame.shape[1], x2), min(frame.shape[0], y2)

                emb = face.embedding.astype(np.float32)
                best, best_score = None, -1.0
                for p in self.people:
                    s = self.cosine(emb, p["emb"])
                    if s > best_score:
                        best_score = s
                        best = p

                sim_percent = max(0.0, min(100.0, best_score * 100.0))

                if best and best_score >= TH:
                    label = f"{best['name']} | {sim_percent:.1f}%"
                    color = (0, 255, 0)
                    if self.can_mark_now(best["person_id"]):
                        self.mark_attendance(best)
                else:
                    label = f"Không xác định | {sim_percent:.1f}%"
                    color = (0, 0, 255)

                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                frame = put_vietnamese_text(frame, label, (x1, max(10, y1-32)), font_size=24, color=color, thickness=2)

            frame = put_vietnamese_text(frame, f"Đã điểm danh: {len(attendance_list)} | ESC: Thoát", (20, frame.shape[0]-30), font_size=22, color=(255,255,255), thickness=1)

            # Resize khung hình cho vừa giao diện
            frame_resized = cv2.resize(frame, (800, 600))
            frame_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            imgtk = ImageTk.PhotoImage(img)
            self.camera_label.imgtk = imgtk
            self.camera_label.configure(image=imgtk)

        self.root.after(30, self.update_camera)

    @staticmethod
    def cosine(a, b):
        a = a / (np.linalg.norm(a) + 1e-9)
        b = b / (np.linalg.norm(b) + 1e-9)
        return float(np.dot(a, b))

    @staticmethod
    def can_mark_now(person_id):
        now = time()
        last = last_mark_time.get(person_id, 0.0)
        if now - last < COOLDOWN_SEC:
            return False
        last_mark_time[person_id] = now
        return True

    def on_closing(self):
        self.camera_running = False
        if hasattr(self, 'cap'):
            self.cap.release()
        self.root.destroy()


def mark_sqlite(meeting_id, person_id, score, camera_id="cam0", db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("""
            INSERT INTO attendance_events(meeting_id, person_id, event_type, ts, confidence, camera_id)
            VALUES (?, ?, 'checkin', ?, ?, ?)
        """, (meeting_id, person_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), float(score), camera_id))
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python DiemDanhKhuonMat.py <meeting_id>")
        sys.exit(1)
    meeting_id = sys.argv[1]
    app = AttendanceGUI(meeting_id)