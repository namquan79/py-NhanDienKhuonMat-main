import tkinter as tk
from tkinter import ttk, messagebox
from services.DuLieuKhuonMat_Service import FaceDataService
from services.TaoCuocHopMoi_Services import TaoCuocHopMoiService
from datetime import datetime

class TaoCuocHopMoiPage:

    def _format_datetime(self, date_str, time_str):
        """Chuyển đổi ngày (dd/mm/yyyy) và giờ (HH:MM) thành chuỗi ISO 'YYYY-MM-DD HH:MM:SS'"""
        try:
            day, month, year = map(int, date_str.split('/'))
            return f"{year:04d}-{month:02d}-{day:02d} {time_str}:00"
        except (ValueError, AttributeError):
            return None


    def __init__(self, root):
        self.root = root
        self.root.title("Tạo cuộc họp mới")
        self.root.state("zoomed")
        self.root.minsize(1260, 760)
        self.root.configure(bg="#eef2f7")

        self.selected_people = set()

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
            rowheight=28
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
            text="TẠO CUỘC HỌP MỚI",
            style="Header.TLabel"
        ).pack(expand=True)

        main = tk.Frame(self.root, bg="#eef2f7")
        main.pack(fill="both", expand=True, padx=18, pady=18)

        # Chia 3 cột
        self.left_card = tk.Frame(main, bg="white", bd=1, relief="solid", width=420)
        self.left_card.pack(side="left", fill="y", padx=(0, 10))
        self.left_card.pack_propagate(False)

        self.center_card = tk.Frame(main, bg="white", bd=1, relief="solid")
        self.center_card.pack(side="left", fill="both", expand=True, padx=(0, 10))

        self.right_card = tk.Frame(main, bg="white", bd=1, relief="solid", width=320)
        self.right_card.pack(side="right", fill="y")
        self.right_card.pack_propagate(False)

        self._build_left_panel()
        self._build_center_panel()
        self._build_right_panel()

    # =========================
    # PANEL TRÁI - THÔNG TIN CUỘC HỌP
    # =========================
    def _build_left_panel(self):
        body = tk.Frame(self.left_card, bg="white")
        body.pack(fill="both", expand=True, padx=18, pady=16)

        ttk.Label(body, text="Thông tin cuộc họp", style="SectionTitle.TLabel").pack(anchor="w", pady=(0, 14))

        form = tk.Frame(body, bg="white")
        form.pack(fill="x")

        self._create_labeled_entry(form, "Tên cuộc họp")
        self.entry_title = self._last_entry

        self._create_labeled_entry(form, "Ngày họp (dd/mm/yyyy)")
        self.entry_date = self._last_entry

        self._create_labeled_entry(form, "Giờ bắt đầu (HH:MM)")
        self.entry_start_time = self._last_entry

        self._create_labeled_entry(form, "Giờ kết thúc (HH:MM)")
        self.entry_end_time = self._last_entry

        self._create_labeled_entry(form, "Địa điểm")
        self.entry_location = self._last_entry

        self._create_labeled_entry(form, "Người chủ trì")
        self.entry_host = self._last_entry

        ttk.Label(form, text="Mô tả / nội dung", style="Label.TLabel").pack(anchor="w", pady=(0, 6))
        self.txt_description = tk.Text(
            form,
            height=6,
            font=("Arial", 11),
            relief="flat",
            highlightthickness=1,
            highlightbackground="#cfd4dc",
            highlightcolor="#0d6efd",
            bg="white",
            wrap="word"
        )
        self.txt_description.pack(fill="x", pady=(0, 14))

        ttk.Label(form, text="Trạng thái", style="Label.TLabel").pack(anchor="w", pady=(0, 6))
        self.cbo_status = ttk.Combobox(
            form,
            values=["Nháp", "Sẵn sàng điểm danh", "Đang diễn ra"],
            state="readonly",
            font=("Arial", 11)
        )
        self.cbo_status.pack(fill="x", pady=(0, 14), ipady=4)
        self.cbo_status.set("Nháp")

        ttk.Label(form, text="Ghi chú", style="Label.TLabel").pack(anchor="w", pady=(0, 6))
        self.txt_note = tk.Text(
            form,
            height=4,
            font=("Arial", 11),
            relief="flat",
            highlightthickness=1,
            highlightbackground="#cfd4dc",
            highlightcolor="#0d6efd",
            bg="white",
            wrap="word"
        )
        self.txt_note.pack(fill="x")

    def _create_labeled_entry(self, parent, label_text):
        ttk.Label(parent, text=label_text, style="Label.TLabel").pack(anchor="w", pady=(0, 6))
        entry = tk.Entry(
            parent,
            font=("Arial", 12),
            relief="flat",
            highlightthickness=1,
            highlightbackground="#cfd4dc",
            highlightcolor="#0d6efd",
            bg="white"
        )
        entry.pack(fill="x", ipady=8, pady=(0, 14))
        self._last_entry = entry

    # =========================
    # PANEL GIỮA - CHỌN NGƯỜI THAM GIA
    # =========================
    def _build_center_panel(self):
        body = tk.Frame(self.center_card, bg="white")
        body.pack(fill="both", expand=True, padx=18, pady=16)

        top = tk.Frame(body, bg="white")
        top.pack(fill="x", pady=(0, 12))

        ttk.Label(top, text="Danh sách người tham gia", style="SectionTitle.TLabel").pack(side="left")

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
            width=28
        )
        self.entry_search.pack(side="left", ipady=7, padx=(0, 8))
        self.entry_search.insert(0, "")

        tk.Button(
            search_wrap,
            text="Tìm",
            font=("Arial", 10, "bold"),
            bg="#0d6efd",
            fg="white",
            bd=0,
            padx=14,
            pady=8,
            command=self.search_people
        ).pack(side="left")

        filter_row = tk.Frame(body, bg="white")
        filter_row.pack(fill="x", pady=(0, 12))

        ttk.Label(filter_row, text="Lọc phòng ban:", style="Small.TLabel").pack(side="left", padx=(0, 8))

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
            text="Áp dụng",
            font=("Arial", 10, "bold"),
            bg="#198754",
            fg="white",
            bd=0,
            padx=14,
            pady=7,
            command=self.filter_people
        ).pack(side="left", padx=(10, 0))

        tk.Button(
            filter_row,
            text="Chọn tất cả",
            font=("Arial", 10, "bold"),
            bg="#6f42c1",
            fg="white",
            bd=0,
            padx=14,
            pady=7,
            command=self.select_all_people
        ).pack(side="left", padx=(10, 0))

        tk.Button(
            filter_row,
            text="Bỏ chọn",
            font=("Arial", 10, "bold"),
            bg="#dc3545",
            fg="white",
            bd=0,
            padx=14,
            pady=7,
            command=self.clear_selection
        ).pack(side="left", padx=(10, 0))

        table_wrap = tk.Frame(body, bg="white")
        table_wrap.pack(fill="both", expand=True)

        columns = ("chon", "ma_nv", "ho_ten", "phong_ban")
        self.tree_people = ttk.Treeview(
            table_wrap,
            columns=columns,
            show="headings",
            selectmode="extended"
        )

        self.tree_people.heading("chon", text="Chọn")
        self.tree_people.heading("ma_nv", text="Mã NV")
        self.tree_people.heading("ho_ten", text="Họ và tên")
        self.tree_people.heading("phong_ban", text="Phòng ban")

        self.tree_people.column("chon", width=70, anchor="center")
        self.tree_people.column("ma_nv", width=120, anchor="center")
        self.tree_people.column("ho_ten", width=260, anchor="w")
        self.tree_people.column("phong_ban", width=160, anchor="center")

        vsb = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree_people.yview)
        self.tree_people.configure(yscrollcommand=vsb.set)

        self.tree_people.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self.tree_people.bind("<Double-1>", self.toggle_person_selection)

        bottom_info = tk.Frame(body, bg="white")
        bottom_info.pack(fill="x", pady=(12, 0))

        self.lbl_count = ttk.Label(
            bottom_info,
            text="Đã chọn: 0 người tham gia",
            style="Small.TLabel"
        )
        self.lbl_count.pack(side="left")

        self.lbl_tip = ttk.Label(
            bottom_info,
            text="Mẹo: Nhấp đúp vào dòng để chọn / bỏ chọn",
            style="Small.TLabel"
        )
        self.lbl_tip.pack(side="right")

    # =========================
    # PANEL PHẢI - TÓM TẮT VÀ NÚT THAO TÁC
    # =========================
    def _build_right_panel(self):
        body = tk.Frame(self.right_card, bg="white")
        body.pack(fill="both", expand=True, padx=18, pady=16)

        ttk.Label(body, text="Tóm tắt cuộc họp", style="SectionTitle.TLabel").pack(anchor="w", pady=(0, 12))

        summary_box = tk.Frame(body, bg="#f8fafc", bd=1, relief="solid")
        summary_box.pack(fill="x", pady=(0, 16))

        self.lbl_summary_title = self._summary_item(summary_box, "Tên cuộc họp:", "-")
        self.lbl_summary_time = self._summary_item(summary_box, "Thời gian:", "-")
        self.lbl_summary_location = self._summary_item(summary_box, "Địa điểm:", "-")
        self.lbl_summary_host = self._summary_item(summary_box, "Chủ trì:", "-")
        self.lbl_summary_count = self._summary_item(summary_box, "Số người tham gia:", "0")

        ttk.Label(body, text="Thao tác", style="SectionTitle.TLabel").pack(anchor="w", pady=(0, 12))

        btn_wrap = tk.Frame(body, bg="white")
        btn_wrap.pack(fill="x")

        tk.Button(
            btn_wrap,
            text="💾 Lưu cuộc họp",
            font=("Arial", 11, "bold"),
            bg="#198754",
            fg="white",
            bd=0,
            padx=12,
            pady=11,
            command=self.save_meeting
        ).pack(fill="x", pady=(0, 10))

        tk.Button(
            btn_wrap,
            text="📸 Lưu và bắt đầu điểm danh",
            font=("Arial", 11, "bold"),
            bg="#0d6efd",
            fg="white",
            bd=0,
            padx=12,
            pady=11,
            command=self.save_and_start_attendance
        ).pack(fill="x", pady=(0, 10))

        tk.Button(
            btn_wrap,
            text="🔄 Làm mới biểu mẫu",
            font=("Arial", 11, "bold"),
            bg="#6c757d",
            fg="white",
            bd=0,
            padx=12,
            pady=11,
            command=self.reset_form
        ).pack(fill="x", pady=(0, 10))

        tk.Button(
            btn_wrap,
            text="❌ Đóng",
            font=("Arial", 11, "bold"),
            bg="#dc3545",
            fg="white",
            bd=0,
            padx=12,
            pady=11,
            command=self.root.destroy
        ).pack(fill="x")

        guide_box = tk.Frame(body, bg="#f8fafc", bd=1, relief="solid")
        guide_box.pack(fill="both", expand=True, pady=(18, 0))

        ttk.Label(guide_box, text="Hướng dẫn", style="SectionTitle.TLabel").pack(anchor="w", padx=12, pady=(10, 6))

        guide_text = (
            "- Nhập đầy đủ tên cuộc họp, thời gian, địa điểm.\n"
            "- Chọn người tham gia từ danh sách ở giữa.\n"
            "- Có thể lọc theo phòng ban hoặc tìm theo tên / mã NV.\n"
            "- Bấm “Lưu cuộc họp” để tạo cuộc họp mới.\n"
            "- Bấm “Lưu và bắt đầu điểm danh” để chuyển sang camera điểm danh."
        )

        tk.Label(
            guide_box,
            text=guide_text,
            justify="left",
            anchor="w",
            font=("Arial", 10),
            bg="#f8fafc",
            fg="#374151",
            wraplength=260
        ).pack(fill="x", padx=12, pady=(0, 12))

        self._bind_summary_update_events()

    def _summary_item(self, parent, label_text, value_text):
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
            wraplength=250
        )
        value_label.pack(anchor="w", pady=(2, 0))
        return value_label

    # =========================
    # DATA MẪU
    # =========================
    def _load_sample_data(self):
        """Tải danh sách nhân viên từ database."""
        persons = FaceDataService.get_all_persons()
        self.people_data = []
        for p in persons:
            self.people_data.append((
                "☐",
                p["person_id"],
                p["name"],
                p["department"]
            ))
        self.render_people_table(self.people_data)

    def render_people_table(self, data):
        for item in self.tree_people.get_children():
            self.tree_people.delete(item)

        for row in data:
            self.tree_people.insert("", "end", values=row)

    # =========================
    # EVENT / ACTION
    # =========================
    def _bind_summary_update_events(self):
        widgets = [
            self.entry_title,
            self.entry_date,
            self.entry_start_time,
            self.entry_end_time,
            self.entry_location,
            self.entry_host,
        ]
        for w in widgets:
            w.bind("<KeyRelease>", self.update_summary)

        self.cbo_status.bind("<<ComboboxSelected>>", self.update_summary)

    def toggle_person_selection(self, event=None):
        item_id = self.tree_people.focus()
        if not item_id:
            return

        values = list(self.tree_people.item(item_id, "values"))
        person_id = values[1]

        if person_id in self.selected_people:
            self.selected_people.remove(person_id)
            values[0] = "☐"
        else:
            self.selected_people.add(person_id)
            values[0] = "☑"

        self.tree_people.item(item_id, values=values)
        self.update_summary()

    def select_all_people(self):
        self.selected_people.clear()
        for item_id in self.tree_people.get_children():
            values = list(self.tree_people.item(item_id, "values"))
            person_id = values[1]
            self.selected_people.add(person_id)
            values[0] = "☑"
            self.tree_people.item(item_id, values=values)
        self.update_summary()

    def clear_selection(self):
        self.selected_people.clear()
        for item_id in self.tree_people.get_children():
            values = list(self.tree_people.item(item_id, "values"))
            values[0] = "☐"
            self.tree_people.item(item_id, values=values)
        self.update_summary()

    def search_people(self):
        keyword = self.entry_search.get().strip().lower()
        dept = self.cbo_department.get().strip()

        filtered = []
        for row in self.people_data:
            _, ma_nv, ho_ten, phong_ban = row
            if dept != "Tất cả" and phong_ban != dept:
                continue
            if keyword and keyword not in ma_nv.lower() and keyword not in ho_ten.lower():
                continue

            check = "☑" if ma_nv in self.selected_people else "☐"
            filtered.append((check, ma_nv, ho_ten, phong_ban))

        self.render_people_table(filtered)

    def filter_people(self):
        self.search_people()

    def update_summary(self, event=None):
        title = self.entry_title.get().strip() or "-"
        date_text = self.entry_date.get().strip()
        start_text = self.entry_start_time.get().strip()
        end_text = self.entry_end_time.get().strip()
        location = self.entry_location.get().strip() or "-"
        host = self.entry_host.get().strip() or "-"

        time_text = "-"
        if date_text or start_text or end_text:
            time_text = f"{date_text} | {start_text} - {end_text}".strip(" |")

        self.lbl_summary_title.config(text=title)
        self.lbl_summary_time.config(text=time_text)
        self.lbl_summary_location.config(text=location)
        self.lbl_summary_host.config(text=host)
        self.lbl_summary_count.config(text=str(len(self.selected_people)))
        self.lbl_count.config(text=f"Đã chọn: {len(self.selected_people)} người tham gia")

    def validate_form(self):
        title = self.entry_title.get().strip()
        date_text = self.entry_date.get().strip()
        start_text = self.entry_start_time.get().strip()
        location = self.entry_location.get().strip()

        if not title:
            return False, "Vui lòng nhập tên cuộc họp."
        if not date_text:
            return False, "Vui lòng nhập ngày họp."
        if not start_text:
            return False, "Vui lòng nhập giờ bắt đầu."
        if not location:
            return False, "Vui lòng nhập địa điểm."
        if len(self.selected_people) == 0:
            return False, "Vui lòng chọn ít nhất 1 người tham gia."
        return True, "Hợp lệ"

    def save_meeting(self):
        ok, msg = self.validate_form()
        if not ok:
            messagebox.showwarning("Thiếu thông tin", msg)
            return

        # Tạo mã cuộc họp tự động (VD: MT20250321143000)
        meeting_id = f"MT{datetime.now().strftime('%Y%m%d%H%M%S')}"

        # Lấy dữ liệu từ form
        title = self.entry_title.get().strip()
        date_str = self.entry_date.get().strip()
        start_time_str = self.entry_start_time.get().strip()
        end_time_str = self.entry_end_time.get().strip()
        location = self.entry_location.get().strip()
        host = self.entry_host.get().strip()
        description = self.txt_description.get("1.0", tk.END).strip()
        status_map = {"Nháp": "DRAFT", "Sẵn sàng điểm danh": "OPEN", "Đang diễn ra": "ONGOING"}
        status = status_map.get(self.cbo_status.get(), "DRAFT")

        # Định dạng thời gian
        start_time = self._format_datetime(date_str, start_time_str)
        end_time = self._format_datetime(date_str, end_time_str) if end_time_str else None

        if not start_time:
            messagebox.showerror("Lỗi", "Định dạng ngày/giờ không hợp lệ. Vui lòng nhập dd/mm/yyyy và HH:MM")
            return

        # Lưu cuộc họp
        try:
            TaoCuocHopMoiService.tao_cuoc_hop(
                meeting_id=meeting_id,
                title=title,
                start_time=start_time,
                end_time=end_time,
                location=location,
                host_id=host,
                description=description,
                status=status
            )

            # Lưu danh sách người tham gia
            person_ids = list(self.selected_people)
            if person_ids:
                TaoCuocHopMoiService.them_nguoi_tham_gia(meeting_id, person_ids, role='attendee')

            messagebox.showinfo("Thành công",
                                f"Đã tạo cuộc họp thành công.\n\nMã cuộc họp: {meeting_id}\nTên: {title}\nSố người tham gia: {len(person_ids)}")
            if messagebox.askyesno("Thông báo", "Đóng cửa sổ tạo cuộc họp?"):
                self.root.destroy()

        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể lưu cuộc họp:\n{str(e)}")

    def save_and_start_attendance(self):
        ok, msg = self.validate_form()
        if not ok:
            messagebox.showwarning("Thiếu thông tin", msg)
            return
        # Lưu cuộc họp trước (gọi lại save_meeting nhưng không đóng form)
        meeting_id = f"MT{datetime.now().strftime('%Y%m%d%H%M%S')}"
        title = self.entry_title.get().strip()
        date_str = self.entry_date.get().strip()
        start_time_str = self.entry_start_time.get().strip()
        end_time_str = self.entry_end_time.get().strip()
        location = self.entry_location.get().strip()
        host = self.entry_host.get().strip()
        description = self.txt_description.get("1.0", tk.END).strip()
        status_map = {"Nháp": "DRAFT", "Sẵn sàng điểm danh": "OPEN", "Đang diễn ra": "ONGOING"}
        status = status_map.get(self.cbo_status.get(), "DRAFT")
        start_time = self._format_datetime(date_str, start_time_str)
        end_time = self._format_datetime(date_str, end_time_str) if end_time_str else None

        if not start_time:
            messagebox.showerror("Lỗi", "Định dạng ngày/giờ không hợp lệ.")
            return

        try:
            TaoCuocHopMoiService.tao_cuoc_hop(meeting_id, title, start_time, end_time, location, host, description,
                                              status)
            person_ids = list(self.selected_people)
            if person_ids:
                TaoCuocHopMoiService.them_nguoi_tham_gia(meeting_id, person_ids, role='attendee')

            messagebox.showinfo("Thành công", f"Đã lưu cuộc họp {meeting_id}. Chuyển sang điểm danh...")

        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể lưu cuộc họp:\n{str(e)}")

    def reset_form(self):
        self.entry_title.delete(0, tk.END)
        self.entry_date.delete(0, tk.END)
        self.entry_start_time.delete(0, tk.END)
        self.entry_end_time.delete(0, tk.END)
        self.entry_location.delete(0, tk.END)
        self.entry_host.delete(0, tk.END)
        self.txt_description.delete("1.0", tk.END)
        self.txt_note.delete("1.0", tk.END)
        self.cbo_status.set("Nháp")
        self.entry_search.delete(0, tk.END)
        self.cbo_department.set("Tất cả")

        self.clear_selection()
        self.render_people_table(self.people_data)
        self.update_summary()


if __name__ == "__main__":
    root = tk.Tk()
    app = TaoCuocHopMoiPage(root)
    root.mainloop()