from transcribe import transcribe_audio, preprocess_audio
from summarize import summarize_text
from flask import Flask, render_template, request, redirect, url_for, session, send_file
from flask import jsonify
import sqlite3
import os
import io
app = Flask(__name__)
app.secret_key = "transcribeflow_secret_key"

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"mp3", "wav"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "users.db")

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def create_user(username, password):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def validate_user(username, password):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )
    user = cursor.fetchone()
    conn.close()
    return user

@app.route("/", methods=["GET", "POST"])
def login():
    message = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = validate_user(username, password)

        if user:
            session["user"] = username
            return redirect(url_for("home"))
        else:
            message = "Invalid username or password"
       

    return render_template("login.html", message=message)

@app.route("/signup", methods=["GET", "POST"])
def signup():
    message = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        success = create_user(username, password)

        if success:
            return redirect(url_for("login"))
        else:
            message = "Username already exists"

    return render_template("signup.html", message=message)

@app.route("/home", methods=["GET", "POST"])
def home():

    if "user" not in session:
        return redirect(url_for("login"))
    
    message = None
    transcription = None
    summary = None
    
    if request.method == "POST":
        audio_file = request.files.get("audio")

        if audio_file and allowed_file(audio_file.filename):
            filename = audio_file.filename
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            audio_file.save(filepath)

            transcription = transcribe_audio(filepath)

            summary = summarize_text(transcription)

            message = "Processing completed successfully!"

        else:
            message = "Only MP3 and WAV files are allowed."

    return render_template("home.html",
                           username=session["user"],
                           message=message,
                       transcription=transcription,
                       summary=summary)

@app.route("/change_password", methods=["POST"])
def change_password():
    if "user" not in session:
        return redirect(url_for("login"))

    old = request.form["old_password"]
    new = request.form["new_password"]

    if validate_user(session["user"], old):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET password=? WHERE username=?",
                       (new, session["user"]))
        conn.commit()
        conn.close()

        return "Password Updated"

@app.route("/transcripts")
def transcripts():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT filename, transcription, uploaded_at FROM audio_files WHERE user_id=?",
        (session["user_id"],)
    )
    data = cursor.fetchall()
    conn.close()

    return render_template("transcripts.html", data=data)

@app.route('/live_transcribe', methods=['POST'])
def live_transcribe():
    if 'audio' not in request.files:
        return jsonify({"error": "No audio file"}), 400

    audio_file = request.files['audio']

    raw_path = os.path.join("uploads", "live_raw.webm")
    processed_path = os.path.join("uploads", "live_processed.wav")

    audio_file.save(raw_path)

    preprocess_audio(raw_path, processed_path)
    transcription = transcribe_audio(processed_path)
    summary = summarize_text(transcription)

    return jsonify({
        "transcription": transcription,
        "summary": summary
    })

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

@app.route("/download_transcription")
def download_transcription():
    text = request.args.get("text")
    return send_file(
        io.BytesIO(text.encode()),
        as_attachment=True,
        download_name="transcription.txt",
        mimetype="text/plain"
    )


@app.route("/download_summary")
def download_summary():
    text = request.args.get("text")
    return send_file(
        io.BytesIO(text.encode()),
        as_attachment=True,
        download_name="summary.txt",
        mimetype="text/plain"
    )

if __name__ == "__main__":
    app.run(debug=True)
