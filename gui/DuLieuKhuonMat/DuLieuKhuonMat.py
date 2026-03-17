import sqlite3
import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk
from tkinter import ttk, messagebox
from services.DuLieuKhuonMat_Service import FaceDataService


class DuLieuKhuonMatPage:
    def __init__(self, root):
        self.root = root
        self.root.title("Dữ liệu khuôn mặt")
        self.root.state("zoomed")
        self.root.configure(bg="#eef2f7")

        self._build_style()
        self._build_ui()
        self._load_sample_data()

    # =========================
    # STYLE
    # =========================
    def _build_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure(
            "Header.TLabel",
            background="#164c7e",
            foreground="white",
            font=("Arial", 22, "bold")
        )
        style.configure(
            "SectionTitle.TLabel",
            background="white",
            foreground="#1f2937",
            font=("Arial", 14, "bold")
        )
        style.configure(
            "Label.TLabel",
            background="white",
            foreground="#1f2937",
            font=("Arial", 11)
        )
        style.configure(
            "Small.TLabel",
            background="white",
            foreground="#6b7280",
            font=("Arial", 10)
        )
        style.configure(
            "Treeview",
            font=("Arial", 10),
            rowheight=30
        )
        style.configure(
            "Treeview.Heading",
            font=("Arial", 10, "bold")
        )

    # =========================
    # UI TỔNG THỂ
    # =========================
    def _build_ui(self):
        header = tk.Frame(self.root, bg="#164c7e", height=78)
        header.pack(fill="x")
        header.pack_propagate(False)

        ttk.Label(
            header,
            text="DỮ LIỆU KHUÔN MẶT",
            style="Header.TLabel"
        ).pack(expand=True)

        main = tk.Frame(self.root, bg="#eef2f7")
        main.pack(fill="both", expand=True, padx=18, pady=18)

        self.left_card = tk.Frame(main, bg="white", bd=1, relief="solid", width=920)
        self.left_card.pack(side="left", fill="both", expand=True, padx=(0, 10))

        self.right_card = tk.Frame(main, bg="white", bd=1, relief="solid", width=360)
        self.right_card.pack(side="right", fill="y")
        self.right_card.pack_propagate(False)

        self._build_left_panel()
        self._build_right_panel()

    # =========================
    # PANEL TRÁI - DANH SÁCH
    # =========================
    def _build_left_panel(self):
        body = tk.Frame(self.left_card, bg="white")
        body.pack(fill="both", expand=True, padx=18, pady=16)

        top = tk.Frame(body, bg="white")
        top.pack(fill="x", pady=(0, 12))

        ttk.Label(top, text="Danh sách dữ liệu người dùng", style="SectionTitle.TLabel").pack(side="left")

        search_wrap = tk.Frame(top, bg="white")
        search_wrap.pack(side="right")

        self.entry_search = tk.Entry(
            search_wrap,
            font=("Arial", 11),
            relief="flat",
            highlightthickness=1,
            highlightbackground="#cfd4dc",
            highlightcolor="#0d6efd",
            bg="white",
            width=30
        )
        self.entry_search.pack(side="left", ipady=7, padx=(0, 8))

        tk.Button(
            search_wrap,
            text="Tìm kiếm",
            font=("Arial", 10, "bold"),
            bg="#0d6efd",
            fg="white",
            bd=0,
            padx=14,
            pady=8,
            command=self.search_data
        ).pack(side="left")

        filter_row = tk.Frame(body, bg="white")
        filter_row.pack(fill="x", pady=(0, 12))

        ttk.Label(filter_row, text="Phòng ban:", style="Small.TLabel").pack(side="left", padx=(0, 8))

        self.cbo_department = ttk.Combobox(
            filter_row,
            values=["Tất cả", "CNTT", "Kế toán", "Hành chính", "Điều dưỡng", "Xét nghiệm", "Khám bệnh"],
            state="readonly",
            font=("Arial", 10),
            width=18
        )
        self.cbo_department.pack(side="left")
        self.cbo_department.set("Tất cả")

        tk.Button(
            filter_row,
            text="Lọc",
            font=("Arial", 10, "bold"),
            bg="#198754",
            fg="white",
            bd=0,
            padx=14,
            pady=7,
            command=self.filter_data
        ).pack(side="left", padx=(10, 0))

        tk.Button(
            filter_row,
            text="Làm mới",
            font=("Arial", 10, "bold"),
            bg="#6c757d",
            fg="white",
            bd=0,
            padx=14,
            pady=7,
            command=self.refresh_data
        ).pack(side="left", padx=(10, 0))

        table_wrap = tk.Frame(body, bg="white")
        table_wrap.pack(fill="both", expand=True)

        columns = ("ma_nv", "ho_ten", "phong_ban", "trang_thai", "so_vector")
        self.tree = ttk.Treeview(
            table_wrap,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        self.tree.heading("ma_nv", text="Mã NV")
        self.tree.heading("ho_ten", text="Họ và tên")
        self.tree.heading("phong_ban", text="Phòng ban")
        self.tree.heading("trang_thai", text="Trạng thái")
        self.tree.heading("so_vector", text="Dữ liệu mặt")

        self.tree.column("ma_nv", width=120, anchor="center")
        self.tree.column("ho_ten", width=280, anchor="w")
        self.tree.column("phong_ban", width=160, anchor="center")
        self.tree.column("trang_thai", width=120, anchor="center")
        self.tree.column("so_vector", width=120, anchor="center")

        vsb = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)

        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_select_row)

        bottom = tk.Frame(body, bg="white")
        bottom.pack(fill="x", pady=(12, 0))

        self.lbl_total = ttk.Label(
            bottom,
            text="Tổng dữ liệu: 0",
            style="Small.TLabel"
        )
        self.lbl_total.pack(side="left")

        self.lbl_hint = ttk.Label(
            bottom,
            text="Chọn 1 dòng để xem chi tiết ở panel bên phải",
            style="Small.TLabel"
        )
        self.lbl_hint.pack(side="right")

    # =========================
    # PANEL PHẢI - CHI TIẾT + THAO TÁC
    # =========================
    def _build_right_panel(self):
        body = tk.Frame(self.right_card, bg="white")
        body.pack(fill="both", expand=True, padx=18, pady=16)

        ttk.Label(body, text="Chi tiết người dùng", style="SectionTitle.TLabel").pack(anchor="w", pady=(0, 12))

        preview_box = tk.Frame(body, bg="#f8fafc", bd=1, relief="solid", height=180)
        preview_box.pack(fill="x")
        preview_box.pack_propagate(False)

        self.lbl_avatar = tk.Label(
            preview_box,
            text="Ảnh khuôn mặt\nPreview",
            font=("Arial", 12, "bold"),
            bg="#f3f4f6",
            fg="#6b7280",
            bd=1,
            relief="flat"
        )
        self.lbl_avatar.pack(fill="both", expand=True, padx=12, pady=12)

        info_box = tk.Frame(body, bg="#f8fafc", bd=1, relief="solid")
        info_box.pack(fill="x", pady=(14, 16))

        self.lbl_person_id = self._info_item(info_box, "Mã nhân viên:", "-")
        self.lbl_name = self._info_item(info_box, "Họ và tên:", "-")
        self.lbl_department = self._info_item(info_box, "Phòng ban:", "-")
        self.lbl_status = self._info_item(info_box, "Trạng thái:", "-")
        self.lbl_vectors = self._info_item(info_box, "Số dữ liệu mặt:", "-")
        self.lbl_updated = self._info_item(info_box, "Cập nhật gần nhất:", "-")

        ttk.Label(body, text="Thao tác", style="SectionTitle.TLabel").pack(anchor="w", pady=(0, 12))

        btn_wrap = tk.Frame(body, bg="white")
        btn_wrap.pack(fill="x")

        tk.Button(
            btn_wrap,
            text="➕ Thêm dữ liệu mới",
            font=("Arial", 11, "bold"),
            bg="#198754",
            fg="white",
            bd=0,
            padx=12,
            pady=11,
            command=self.add_new_data
        ).pack(fill="x", pady=(0, 10))

        tk.Button(
            btn_wrap,
            text="✏️ Sửa thông tin",
            font=("Arial", 11, "bold"),
            bg="#0d6efd",
            fg="white",
            bd=0,
            padx=12,
            pady=11,
            command=self.edit_data
        ).pack(fill="x", pady=(0, 10))

        tk.Button(
            btn_wrap,
            text="🗑️ Xóa dữ liệu",
            font=("Arial", 11, "bold"),
            bg="#dc3545",
            fg="white",
            bd=0,
            padx=12,
            pady=11,
            command=self.delete_data
        ).pack(fill="x", pady=(0, 10))

        tk.Button(
            btn_wrap,
            text="🔍 Xem chi tiết",
            font=("Arial", 11, "bold"),
            bg="#6f42c1",
            fg="white",
            bd=0,
            padx=12,
            pady=11,
            command=self.view_detail
        ).pack(fill="x", pady=(0, 10))

        tk.Button(
            btn_wrap,
            text="🔄 Làm mới dữ liệu",
            font=("Arial", 11, "bold"),
            bg="#6c757d",
            fg="white",
            bd=0,
            padx=12,
            pady=11,
            command=self.refresh_data
        ).pack(fill="x")

        guide_box = tk.Frame(body, bg="#f8fafc", bd=1, relief="solid")
        guide_box.pack(fill="both", expand=True, pady=(18, 0))

        ttk.Label(guide_box, text="Hướng dẫn", style="SectionTitle.TLabel").pack(anchor="w", padx=12, pady=(10, 6))

        guide_text = (
            "- Trang này dùng để quản lý toàn bộ dữ liệu khuôn mặt đã đăng ký.\n"
            "- Có thể tìm theo mã nhân viên hoặc họ tên.\n"
            "- Có thể lọc danh sách theo phòng ban.\n"
            "- Chọn 1 người để xem thông tin chi tiết.\n"
            "- Từ đây có thể thêm mới, sửa hoặc xóa dữ liệu."
        )

        tk.Label(
            guide_box,
            text=guide_text,
            justify="left",
            anchor="w",
            font=("Arial", 10),
            bg="#f8fafc",
            fg="#374151",
            wraplength=280
        ).pack(fill="x", padx=12, pady=(0, 12))

    def _info_item(self, parent, label_text, value_text):
        row = tk.Frame(parent, bg="#f8fafc")
        row.pack(fill="x", padx=12, pady=6)

        tk.Label(
            row,
            text=label_text,
            font=("Arial", 10, "bold"),
            bg="#f8fafc",
            fg="#1f2937",
            anchor="w"
        ).pack(anchor="w")

        value_label = tk.Label(
            row,
            text=value_text,
            font=("Arial", 10),
            bg="#f8fafc",
            fg="#374151",
            anchor="w",
            justify="left",
            wraplength=260
        )
        value_label.pack(anchor="w", pady=(2, 0))
        return value_label

    # =========================
    # DATA MẪU
    # =========================
    def _load_sample_data(self):

        persons = FaceDataService.get_all_persons()

        for row in self.tree.get_children():
            self.tree.delete(row)

        self.data_rows = []

        for p in persons:
            status = p.get("status", "Đã đăng ký")
            vectors = p.get("vectors", 1)
            updated = p.get("updated_at", "N/A")

            self.data_rows.append((
                p["person_id"],
                p["name"],
                p["department"],
                status,
                f"{vectors} vector",
                updated,
                p["face_image"]
            ))

            self.tree.insert(
                "",
                "end",
                values=(
                    p["person_id"],
                    p["name"],
                    p["department"],
                    status,
                    f"{vectors} vector"
                )
            )

        self.lbl_total.config(text=f"Tổng dữ liệu: {len(self.data_rows)}")

    def render_table(self, rows):

        self.data_rows = rows

        for item in self.tree.get_children():
            self.tree.delete(item)

        for row in rows:
            self.tree.insert("", "end", values=row[:5])

        self.lbl_total.config(text=f"Tổng dữ liệu: {len(rows)}")

    # =========================
    # XỬ LÝ SỰ KIỆN
    # =========================
    def on_select_row(self, event=None):

        selected = self.tree.selection()

        if not selected:
            return

        values = self.tree.item(selected[0], "values")
        person_id = values[0]

        matched_row = None

        for row in self.data_rows:
            if row[0] == person_id:
                matched_row = row
                break

        if matched_row is None:
            return

        # ===== HIỂN THỊ THÔNG TIN =====
        self.lbl_person_id.config(text=matched_row[0])
        self.lbl_name.config(text=matched_row[1])
        self.lbl_department.config(text=matched_row[2])
        self.lbl_status.config(text=matched_row[3])
        self.lbl_vectors.config(text=matched_row[4])
        self.lbl_updated.config(text=matched_row[5])

        face_path = matched_row[6]

        # ===== HIỂN THỊ ẢNH =====
        if face_path and Path(face_path).exists():

            img = Image.open(face_path)

            img = img.resize((160, 160))

            photo = ImageTk.PhotoImage(img)

            self.lbl_avatar.config(image=photo, text="")

            self.lbl_avatar.image = photo

        else:

            self.lbl_avatar.config(
                image="",
                text="Chưa có ảnh\nPreview",
                fg="#6b7280"
            )


    def search_data(self):

        keyword = self.entry_search.get().strip()
        dept = self.cbo_department.get()

        persons = FaceDataService.search_person(keyword, dept)

        rows = []

        for p in persons:
            rows.append((
                p["person_id"],
                p["name"],
                p["department"],
                p.get("status", "Đã đăng ký"),
                f'{p.get("vectors", 1)} vector',
                p.get("updated_at", "N/A"),
                p["face_image"]
            ))

        self.render_table(rows)

    def filter_data(self):
        self.search_data()

    def refresh_data(self):

        self.entry_search.delete(0, tk.END)
        self.cbo_department.set("Tất cả")

        self._load_sample_data()

    def add_new_data(self):
        messagebox.showinfo("Thông báo", "Chuyển sang màn hình thêm dữ liệu khuôn mặt mới.")

    def edit_data(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Thông báo", "Vui lòng chọn một người dùng để sửa.")
            return
        messagebox.showinfo("Thông báo", "Chuyển sang màn hình sửa thông tin dữ liệu khuôn mặt.")

    def delete_data(self):

        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning("Thông báo", "Vui lòng chọn một người dùng.")
            return

        values = self.tree.item(selected[0], "values")
        person_id = values[0]
        name = values[1]

        ask = messagebox.askyesno(
            "Xác nhận",
            f"Bạn có chắc muốn xóa dữ liệu của {name}?"
        )

        if ask:
            FaceDataService.delete_person(person_id)

            messagebox.showinfo("Thông báo", "Đã xóa dữ liệu.")

            self._load_sample_data()

    def view_detail(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Thông báo", "Vui lòng chọn một người dùng để xem chi tiết.")
            return

        values = self.tree.item(selected[0], "values")
        messagebox.showinfo(
            "Chi tiết dữ liệu",
            f"Mã NV: {values[0]}\n"
            f"Họ tên: {values[1]}\n"
            f"Phòng ban: {values[2]}\n"
            f"Trạng thái: {values[3]}\n"
            f"Dữ liệu mặt: {values[4]}"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = DuLieuKhuonMatPage(root)
    root.mainloop()