from flask import Flask, render_template, request, redirect, url_for, flash
import csv, os

# app = Flask(__name__)
# app.secret_key = "hostel_secret_key_change_this"  # change for production

# STUDENT_FILE = "students.csv"
# BOOKING_FILE = "bookings.csv"

# # ensure files
# def ensure_files():
#     if not os.path.exists(STUDENT_FILE):
#         with open(STUDENT_FILE, "w", newline="", encoding="utf-8") as f:
#             f.write("ID,Name,Age,Gender,Contact\n")
#     if not os.path.exists(BOOKING_FILE):
#         with open(BOOKING_FILE, "w", newline="", encoding="utf-8") as f:
#             f.write("BookingID,StudentID,RoomNo\n")

def read_students():
    students = []
    if not os.path.exists(STUDENT_FILE):
        return students
    with open(STUDENT_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            students.append(row)
    return students

def read_bookings():
    bookings = []
    if not os.path.exists(BOOKING_FILE):
        return bookings
    with open(BOOKING_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            bookings.append(row)
    return bookings

def write_student(student):
    with open(STUDENT_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([student["ID"], student["Name"], student["Age"], student["Gender"], student["Contact"]])

def write_booking(booking):
    with open(BOOKING_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([booking["BookingID"], booking["StudentID"], booking["RoomNo"]])

ensure_files()

@app.route("/")
def index():
    return render_template("index.html")

# Register student
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        sid = request.form.get("id", "").strip()
        name = request.form.get("name", "").strip()
        age = request.form.get("age", "").strip()
        gender = request.form.get("gender", "").strip()
        contact = request.form.get("contact", "").strip()
        if not (sid and name and age and contact):
            flash("All fields are required!", "error")
            return redirect(url_for("register"))
        students = read_students()
        for s in students:
            if s["ID"] == sid:
                flash(f"Student ID {sid} already exists.", "error")
                return redirect(url_for("register"))
        write_student({"ID": sid, "Name": name, "Age": age, "Gender": gender, "Contact": contact})
        flash("Student registered successfully!", "success")
        return redirect(url_for("view_students"))
    return render_template("register.html")

@app.route("/students")
def view_students():
    students = read_students()
    return render_template("view_students.html", students=students)

# Book a room
@app.route("/book", methods=["GET", "POST"])
def book_room():
    students = read_students()
    if request.method == "POST":
        booking_id = request.form.get("booking_id", "").strip()
        student_id = request.form.get("student_id", "").strip()
        room_no = request.form.get("room_no", "").strip()
        if not (booking_id and student_id and room_no):
            flash("All fields are required!", "error")
            return redirect(url_for("book_room"))
        bookings = read_bookings()
        # check booking id duplicate
        for b in bookings:
            if b["BookingID"] == booking_id:
                flash(f"Booking ID {booking_id} already exists.", "error")
                return redirect(url_for("book_room"))
            if b["RoomNo"] == room_no:
                flash(f"Room {room_no} is already booked.", "error")
                return redirect(url_for("book_room"))
        # check student exists
        found = any(s["ID"] == student_id for s in students)
        if not found:
            flash(f"Student ID {student_id} not found. Please register first.", "error")
            return redirect(url_for("book_room"))
        write_booking({"BookingID": booking_id, "StudentID": student_id, "RoomNo": room_no})
        flash(f"Room {room_no} booked successfully for Student {student_id}!", "success")
        return redirect(url_for("view_bookings"))
    return render_template("book_room.html", students=students)

@app.route("/bookings")
def view_bookings():
    bookings = read_bookings()
    students = {s["ID"]: s for s in read_students()}
    return render_template("view_bookings.html", bookings=bookings, students=students)

# Cancel booking
@app.route("/cancel", methods=["GET", "POST"])
def cancel_booking():
    if request.method == "POST":
        booking_id = request.form.get("booking_id", "").strip()
        if not booking_id:
            flash("Enter Booking ID to cancel", "error")
            return redirect(url_for("cancel_booking"))
        bookings = read_bookings()
        new = [b for b in bookings if b["BookingID"] != booking_id]
        if len(new) == len(bookings):
            flash("Booking ID not found.", "error")
            return redirect(url_for("cancel_booking"))
        # write back
        with open(BOOKING_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["BookingID", "StudentID", "RoomNo"])
            for b in new:
                writer.writerow([b["BookingID"], b["StudentID"], b["RoomNo"]])
        flash(f"Booking {booking_id} cancelled successfully.", "success")
        return redirect(url_for("view_bookings"))
    return render_template("cancel_booking.html")

@app.route("/about")
def about():
    return render_template("about.html")

if __name__ == "__main__":
    # debug True for development only
    app.run(debug=True)
