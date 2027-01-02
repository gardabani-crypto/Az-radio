import os
import subprocess
from flask import Flask, Response, request

app = Flask(__name__)

CHANNELS = {
    "itv": {
        "name": "ITV Radio 90 FM",
        "url": "https://" + "stream.itv.az/rtmp:/radio/playlist.m3u8"
    },
    "asan": {
        "name": "ASAN Radio 100 FM",
        "url": "https://" + "play.asanradio.az/"
    },
    "avto": {
        "name": "Avto FM 107.7",
        "url": "http://" + "5.191.241.101:8000/avtofm"
    },
    "media": {
        "name": "Media FM 105.5",
        "url": "https://" + "icecast.livetv.az/mediafm"
    },
    "enerji": {
        "name": "Radio Enerji 101.1 FM",
        "url": "https://" + "icecast.livetv.az/antennfm"
    }
}

def generate_audio(stream_url, bitrate="24k"):
    cmd = [
        "ffmpeg",
        "-reconnect", "1",
        "-reconnect_streamed", "1",
        "-reconnect_delay_max", "5",
        "-i", stream_url,
        "-vn",
        "-ac", "1",
        "-ar", "22050",
        "-b:a", bitrate,
        "-f", "mp3",
        "pipe:1"
    ]
    
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        while True:
            data = process.stdout.read(4096)
            if not data:
                break
            yield data
    finally:
        process.kill()

@app.route('/')
def index():
    links = [f"<li><b>{v['name']}</b>: /stream/{k}.mp3</li>" for k, v in CHANNELS.items()]
    return f"<h3>Az-Radio Proxy (Low Bitrate 24k)</h3><ul>{''.join(links)}</ul>"

@app.route('/stream')
@app.route('/stream.mp3')
@app.route('/<channel_id>.mp3')
@app.route('/stream/<channel_id>.mp3')
def stream(channel_id="itv"):
    channel = CHANNELS.get(channel_id)
    if not channel:
        return "Channel not found", 404
    
    bitrate = request.args.get("bitrate", "24k")
    
    return Response(
        generate_audio(channel["url"], bitrate=bitrate),
        mimetype="audio/mpeg",
        headers={
            "Cache-Control": "no-cache",
            "icy-name": channel["name"]
        }
    )

@app.route('/playlist.m3u')
def playlist():
    host = request.host_url.rstrip('/').replace('http://', 'https://')
    lines = ["#EXTM3U"]
    for cid, ch in CHANNELS.items():
        lines.append(f"#EXTINF:-1,{ch['name']} (24k)")
        lines.append(f"{host}/stream/{cid}.mp3")
    return Response("\n".join(lines), mimetype="audio/x-mpegurl")

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
