import tkinter as tk
from tkinter import messagebox
import cv2
import requests
from datetime import datetime

# =========================
# BOOK DATABASE
# =========================
BOOKS = {
    "B001": {"name": "Design-Analysis-of-Algorithm", "column": "C1"},
    "B002": {"name": "Digital-Electronics", "column": "C2"},
    "B003": {"name": "Engg-Mathematics-I", "column": "C3"}
}

# =========================
# CURRENT BOOK LOCATIONS
# =========================
BOOK_LOCATIONS = {
    "Design-Analysis-of-Algorithm": None,
    "Software-Engg": None,
    "Engg-Mathematics": None
}

# =========================
# GLOBAL STATE
# =========================
last_scanned_book = None
LAST_SLOT_STATE = {
    "C1": None,
    "C2": None,
    "C3": None,
    "C4": None
}


# =========================
# URLs
# =========================
ESP32_URL = "http://10.123.225.152/status"
GOOGLE_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbyt5FQB5_UKChIb47WESbao3GWMl0gIp-nGzJOiOpNyWZ0amd_h0Ouxd03YcycNNPDL/exec"

# =========================
# GOOGLE SHEET LOGGER
# =========================
def send_to_google(qr, book, action):
    now = datetime.now()
    payload = {
        "date": now.strftime("%d-%m-%Y"),
        "time": now.strftime("%H:%M:%S"),
        "qr": qr,
        "book": book,
        "action": action
    }
    try:
        requests.get(GOOGLE_SCRIPT_URL, params=payload, timeout=5)
    except:
        pass

# =========================
# QR SCAN FUNCTION
# =========================
def scan_qr():
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        return "CAMERA_ERROR"

    detector = cv2.QRCodeDetector()
    qr_data = None

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                return "CAMERA_ERROR"

            data, _, _ = detector.detectAndDecode(frame)
            if data:
                qr_data = data.strip()
                break

            cv2.imshow("Scan Book QR (ESC to Exit)", frame)
            if cv2.waitKey(1) == 27:
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()

    return qr_data

# =========================
# START SCAN (UI ONLY)
# =========================
def start_scan():
    global last_scanned_book

    book_label.config(text="Scanning...")
    slot_label.config(text="......")
    window.update()

    qr_id = scan_qr()

    if qr_id == "CAMERA_ERROR":
        book_label.config(text="Camera Error")
        return

    if qr_id not in BOOKS:
        book_label.config(text="Invalid QR")
        return

    book_name = BOOKS[qr_id]["name"]
    home_column = BOOKS[qr_id]["column"]

    try:
        slot_data = requests.get(ESP32_URL, timeout=3).json()
    except:
        slot_label.config(text="ESP32 Error")
        return

    if slot_data.get(home_column) == 0:
        slot = f"{home_column} (Home Slot)"
    else:
        slot = "This Book Slot is Occupied, use optional slot"

    last_scanned_book = {
        "qr": qr_id,
        "book": book_name,
        "home": home_column
    }

    book_label.config(text=book_name)
    slot_label.config(text=slot)

# =========================
# IR SLOT MONITOR (CORE LOGIC)
# =========================
def monitor_slot():
    global last_scanned_book

    try:
        slot_data = requests.get(ESP32_URL, timeout=3).json()
    except:
        window.after(1000, monitor_slot)
        return

    for slot in ["C1", "C2", "C3", "C4"]:
        current_state = slot_data.get(slot)  # 0 = FREE, 1 = OCCUPIED
        last_state = LAST_SLOT_STATE[slot]

        # Initialize
        if last_state is None:
            LAST_SLOT_STATE[slot] = current_state
            continue

        #  BOOK PLACED (FREE → OCCUPIED)
        if last_state == 0 and current_state == 1:
            if last_scanned_book:
                book = last_scanned_book["book"]
                home = last_scanned_book["home"]

                # Decide final slot (home or backup)
                final_slot = slot

                BOOK_LOCATIONS[book] = final_slot

                send_to_google(
                    last_scanned_book["qr"],
                    book,
                    f"Book PLACED in {final_slot}"
                )

                last_scanned_book = None

        # ✅ BOOK PICKED (OCCUPIED → FREE)
        if last_state == 1 and current_state == 0:
            for book in BOOK_LOCATIONS:
                if BOOK_LOCATIONS[book] == slot:
                    BOOK_LOCATIONS[book] = None

                    send_to_google(
                        "---",
                        book,
                        f"Book PICKED from {slot}"
                    )

        LAST_SLOT_STATE[slot] = current_state

    window.after(1000, monitor_slot)

# =========================
# SEARCH FUNCTION
# =========================
def search_book():
    book = search_entry.get().strip()
    if not book:
        messagebox.showwarning("Input Required", "Enter book name")
        return

    if book not in BOOK_LOCATIONS:
        messagebox.showerror("Not Found", "Book not in system")
        return

    location = BOOK_LOCATIONS[book]
    if location:
        messagebox.showinfo("Book Found", f"{book} is present in {location}")
    else:
        messagebox.showinfo("Not Available", f"{book} is not on the shelf")

# =========================
# TKINTER UI
# =========================
window = tk.Tk()
window.title("Smart Bookshelf System")
window.geometry("820x560")
window.configure(bg="#0f172a")
window.resizable(False, False)

header = tk.Label(
    window,
    text="SHELFIQ:📚 INTELLIGENT BOOKSHELF SYSTEM",
    font=("Segoe UI", 24, "bold"),
    fg="white",
    bg="#040D36"
)
header.pack(fill="x", pady=10)

main = tk.Frame(window, bg="#0f172a")
main.pack(expand=True, fill="both", padx=20, pady=10)

# LEFT CARD
card = tk.Frame(main, bg="#020617")
card.place(x=0, y=0, width=360, height=300)

tk.Label(card, text="Book Name", fg="white", bg="#020617").pack(pady=10)
book_label = tk.Label(card, text="---", font=("Segoe UI", 14, "bold"),
                      fg="#38bdf8", bg="#020617")
book_label.pack()

tk.Label(card, text="Allocated Slot", fg="white", bg="#020617").pack(pady=20)
slot_label = tk.Label(card, text="---", font=("Segoe UI", 14, "bold"),
                      fg="#22c2c5", bg="#020617")
slot_label.pack()

# RIGHT CARD
action = tk.Frame(main, bg="#020617")
action.place(x=400, y=0, width=360, height=300)

scan_btn = tk.Button(
    action,
    text="SCAN BOOK QR",
    font=("Segoe UI", 14, "bold"),
    bg="#229cc5",
    command=start_scan
)
scan_btn.pack(pady=80)

# SEARCH PANEL
search_panel = tk.Frame(main, bg="#020617")
search_panel.place(x=0, y=320, width=760, height=180)

tk.Label(search_panel, text="Search Book Here...",
         font=("Segoe UI", 16, "bold"),
         fg="#38bdf8", bg="#020617").pack(pady=10)

search_entry = tk.Entry(search_panel, font=("Segoe UI", 14), width=30)
search_entry.pack()

search_btn = tk.Button(
    search_panel,
    text="SEARCH",
    font=("Segoe UI", 14, "bold"),
    bg="#38bdf8",
    command=search_book
)
search_btn.pack(pady=10)

# START BACKGROUND MONITOR
monitor_slot()

window.mainloop()
