from flask import Flask, render_template, Response, request, redirect, url_for, session, flash
from koneksi.db import get_connection
import cv2
import numpy as np
import datetime
from detect_parking import YOLODetector

app = Flask(__name__)
app.secret_key = 'kunci_rahasia_anda'

detector = YOLODetector()
latest_terisi = 0

# =============================================
# BAGIAN STREAM VIDEO
# =============================================
def generate_frames():
    global latest_terisi
    cap = cv2.VideoCapture("YOLO.mp4")

    if not cap.isOpened():
        print("[ERROR] Video tidak dapat dibuka.")
        return

    while True:
        success, frame = cap.read()
        if not success:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        try:
            result_frame, detected_kendaraan = detector.detect_and_draw(frame)
            latest_terisi = len(detected_kendaraan)
        except Exception as e:
            print(f"[ERROR] Deteksi gagal: {e}")
            continue

        # Tambahkan overlay teks ke frame
        total_slot = 27
        terisi = latest_terisi
        kosong = total_slot - terisi

        cv2.rectangle(result_frame, (10, 10), (310, 90), (0, 0, 0), -1)
        cv2.putText(result_frame, f"Total Mobil: {terisi}", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
        cv2.putText(result_frame, f"Slot Kosong: {kosong}", (20, 75),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

        ret, buffer = cv2.imencode('.jpg', result_frame)
        if not ret:
            continue

        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')



# =============================================
# ROUTES
# =============================================

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')


# ======================= LOGIN =======================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f"Selamat datang, {user['username']}!", "success")

            # Redirect sesuai role
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user['role'] == 'petugas':
                return redirect(url_for('petugas_dashboard'))
            elif user['role'] == 'pengguna':
                return redirect(url_for('pengguna_dashboard'))

        flash("Login gagal. Username atau password salah.", "danger")

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("Anda telah logout.", "info")
    return redirect(url_for('index'))


# ======================= ADMIN =======================
@app.route('/admin')
def admin_dashboard():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))

    return render_template('admin_dashboard.html')

# =============================================
# RUN
# =============================================
if __name__ == '__main__':
    app.run(debug=True)
