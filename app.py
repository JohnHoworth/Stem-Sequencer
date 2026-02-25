import os
import sys
import subprocess
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

app = Flask(__name__)

# CONFIG
UPLOAD_FOLDER = os.path.join('static', 'uploads') 
RESULTS_FOLDER = os.path.join('static', 'separated')
ALLOWED_EXTENSIONS = {'mp3', 'wav', 'mp4', 'm4a', 'flac'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024 

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/upload-process', methods=['POST'])
def upload_process():
    if 'file' not in request.files: return jsonify({'error': 'No file'}), 400
    file = request.files['file']
    if file.filename == '': return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        try:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            song_name = os.path.splitext(filename)[0]
            print(f"Server: Separating '{filename}'...")

            # Run Demucs
            command = [sys.executable, "-m", "demucs", "-n", "htdemucs", "--mp3", "--out", RESULTS_FOLDER, filepath]
            subprocess.run(command, capture_output=True, text=True) 

            base_path = f"/static/separated/htdemucs/{song_name}"
            
            return jsonify({
                'status': 'success',
                'title': song_name,
                'stems': [
                    {'name': 'original', 'url': f"/static/uploads/{filename}"},
                    {'name': 'drums', 'url': f"{base_path}/drums.mp3"},
                    {'name': 'bass', 'url': f"{base_path}/bass.mp3"},
                    {'name': 'vocals', 'url': f"{base_path}/vocals.mp3"},
                    {'name': 'other', 'url': f"{base_path}/other.mp3"}
                ]
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    return jsonify({'error': 'Invalid file'}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5000)