import os
import subprocess
from flask import Flask, Response, request

app = Flask(__name__)

# Список азербайджанских радиостанций
CHANNELS = {
    "itv": {
        "name": "ITV Radio (32 kbps)",
        "url": "https://itv.az"
    }
}

@app.route('/stream')
@app.route('/stream.mp3')
@app.route('/<channel_id>.mp3')
def stream(channel_id="itv"):
    channel = CHANNELS.get(channel_id, CHANNELS["itv"])
    source_url = channel["url"]

    cmd = [
        'ffmpeg',
        '-reconnect', '1',
        '-reconnect_streamed', '1',
        '-reconnect_delay_max', '5',
        '-i', source_url,
        '-vn',
        '-c:a', 'libmp3lame',
        '-b:a', '32k',
        '-ar', '22050',
        '-ac', '1',
        '-fflags', '+nobuffer',
        '-flags', 'low_delay',
        '-f', 'mp3',
        '-'
    ]

    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        bufsize=4096
    )

    def generate():
        try:
            while True:
                data = process.stdout.read(4096)
                if not data:
                    break
                yield data
        finally:
            process.kill()

    headers = {
        'Content-Type': 'audio/mpeg',
        'Cache-Control': 'no-cache, no-store, must-revalidate',
        'Pragma': 'no-cache',
        'Expires': '0',
        'Connection': 'keep-alive',
        'icy-name': channel["name"],
        'icy-br': '32',
        'icy-pub': '0'
    }

    return Response(generate(), headers=headers, direct_passthrough=True)

@app.route('/')
def index():
    host = request.host_url.rstrip('/')
    return f'''
    <html>
    <body style="background:#111; color:#fff; font-family:sans-serif; padding:20px;">
        <h3>Az-Radio (32 kbps — экономия трафика)</h3>
        <audio controls autoplay src="/stream.mp3"></audio>
        <p><b>Прямая ссылка для Droid Radio:</b><br>
        <code style="background:#222; padding:6px; display:inline-block; margin-top:5px;">{host}/stream.mp3</code></p>
        <a href="/playlist.m3u"><button style="padding:10px 15px; font-size:16px;">Скачать playlist.m3u</button></a>
    </body>
    </html>
    '''

@app.route('/playlist.m3u')
def playlist():
    host = request.host_url.rstrip('/')
    lines = [
        "#EXTM3U",
        f"#EXTINF:-1,{CHANNELS['itv']['name']}",
        f"{host}/stream.mp3"
    ]
    return Response(
        "\n".join(lines),
        mimetype='audio/x-mpegurl',
        headers={'Content-Disposition': 'attachment; filename="az-radio.m3u"'}
    )

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)
