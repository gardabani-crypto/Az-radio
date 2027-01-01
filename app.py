import subprocess
from flask import Flask, Response, request

app = Flask(__name__)

SOURCE_URL = "https://stream." + "itv.az/rtmp:/radio/playlist.m3u8"

@app.route('/stream')
def stream():
    cmd = [
        'ffmpeg',
        '-reconnect', '1',
        '-reconnect_streamed', '1',
        '-reconnect_delay_max', '5',
        '-i', SOURCE_URL,
        '-vn',
        '-c:a', 'libmp3lame',
        '-b:a', '32k',
        '-ar', '22050',
        '-ac', '1',
        '-f', 'mp3',
        '-'
    ]
    
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    
    def generate():
        try:
            while True:
                data = process.stdout.read(4096)
                if not data:
                    break
                yield data
        finally:
            process.kill()

    return Response(generate(), mimetype='audio/mpeg')

@app.route('/')
def index():
    return '''
    <h3>Az-Radio (32 kbps)</h3>
    <audio controls autoplay src="/stream"></audio><br><br>
    <a href="/playlist.m3u"><button style="padding:12px 20px; font-size:16px;">Скачать плейлист для RadioDroid</button></a>
    '''

