import threading
import webbrowser

import uvicorn

from app import app

threading.Timer(2, webbrowser.open, args=["http://127.0.0.1:8765"]).start()
uvicorn.run(app, host="127.0.0.1", port=8765, access_log=False)
