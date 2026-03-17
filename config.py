import sys
from pathlib import Path

if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).resolve().parent

# ===================== ĐƯỜNG DẪN DATABASE =====================
DB_PATH = BASE_DIR / "data" / "attendance.db"

# ===================== CẤU HÌNH CAMERA =====================
# Loại camera: "usb" hoặc "rtsp"
CAMERA_TYPE = "rtsp"  # Đã chuyển sang dùng camera IP

# Cấu hình cho camera USB
USB_CAMERA_INDEX = 0  # số nguyên: 0, 1, 2,...

# Cấu hình cho camera RTSP - ĐÃ CẬP NHẬT THEO THÔNG TIN CỦA BẠN
RTSP_URL = "rtsp://Dungdv:Bvtp@178@10.10.12.201:554/cam/realmonitor?channel=1&subtype=0"

# Thư mục lưu ảnh khuôn mặt (nếu cần dùng chung)
FACES_DIR = BASE_DIR / "data" / "faces"


def get_camera_source():
    """
    Trả về nguồn camera dựa vào cấu hình CAMERA_TYPE
    - Nếu là usb: trả về số index (int)
    - Nếu là rtsp: trả về URL (string)
    """
    if CAMERA_TYPE == "usb":
        return USB_CAMERA_INDEX
    elif CAMERA_TYPE == "rtsp":
        return RTSP_URL
    else:
        raise ValueError(f"Loại camera không hợp lệ: {CAMERA_TYPE}")


def open_camera():
    """
    Mở camera với cấu hình hiện tại
    Trả về đối tượng VideoCapture hoặc None nếu lỗi
    """
    import cv2
    source = get_camera_source()
    print(f"Đang mở camera: {source}")  # Thêm dòng log để debug
    cap = cv2.VideoCapture(source)

    # Kiểm tra kết nối
    if not cap.isOpened():
        print("Không thể kết nối đến camera RTSP")
    else:
        print("Kết nối camera thành công")

    return cap


# ===================== ĐƯỜNG DẪN CÁC MODULE =====================
# GUI
GUI_ENROLL_IMAGE = BASE_DIR / "gui" / "DangKy" / "DangKyKhuonMat_Anh.py"
GUI_CUOCHOP_TAOCUOCHOP = BASE_DIR / "gui" / "CuocHop" / "TaoCuocHopMoi.py"
GUI_DULIEUKHUONMAT = BASE_DIR / "gui" / "DuLieuKhuonMat" / "DuLieuKhuonMat.py"
GUI_ENROLL_CAMERA = BASE_DIR / "gui" / "DangKy" / "FormDangKyKhuonMat_Camera.py"

# SERVICES
SERVICES_DANGKYKHUONMAT_CHONFILE = BASE_DIR / "services" / "DangKyKhuonMat_Anh_ChonFile.py"
SERVICES_DANGKYKHUONMAT_CAMERA = BASE_DIR / "services" / "DangKyKhuonMat_Camera.py"
SERVICES_DULIEUKHUONMAT = BASE_DIR / "services" / "DuLieuKhuonMat_Service.py"
SERVICES_KHOITAODULIEU = BASE_DIR / "services" / "KhoiTaoDuLieu.py"
SERVICES_TAOCUOCHOPMOI = BASE_DIR / "services" / "TaoCuocHopMoi_Services.py"
SERVICES_DIEMDANH = BASE_DIR / "services" / "DiemDanhKhuonMat.py"
