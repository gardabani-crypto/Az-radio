import subprocess
from flask import Flask, Response

app = Flask(__name__)

SOURCE_URL = "https://audiostr.atv." + "az/
SOURCE_URL = "https://audiostr.atv." + "az/
@app.route('/stream')
def stream():
    cmd = [
        'ffmpeg',
        '-i', SOURCE_URL,
              '-vn',
        '-c:a', 'libmp3lame',
        '-b:a', '32k',
        '-ar', '22050',
        '-ac', '1',
        '-f', 'mp3',
        'pipe:1'
    ]
    p = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE
    )
    def gen():
        while True:
            d = p.stdout.read(4096)
            if not d:
                break
            yield d
    return Response(
        gen(),
        mimetype='audio/mpeg'
    )

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=10000) 
