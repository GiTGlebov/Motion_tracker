from flask import Flask, render_template, send_file, jsonify
from database import get_events, init_db
import os

app = Flask(__name__)

PHOTO_DIR = os.path.expanduser("~/python_projects/motion_camera/photos")

init_db()


@app.route("/")
def index():
    events = get_events(limit=50)
    return render_template("index.html", events=events)

@app.route("/photo/<filename>")
def photo(filename):
    filepath = os.path.join(PHOTO_DIR, filename)
    if os.path.exists(filepath):
        return send_file(filepath, mimetype="image/jpeg")
    return "Фото не найдено", 404

@app.route("/api/events")
def api_events():
    events = get_events(limit=50)
    result = []
    for e in events:
        result.append({
            "id": e[0],
            "timestamp": e[1],
            "ax": e[2], "ay": e[3], "az": e[4],
            "gx": e[5], "gy": e[6], "gz": e[7],
            "accel_total": e[8],
            "photo": os.path.basename(e[9]) if e[9] else None
        })
    return jsonify(result)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
