from threading import Timer
import webbrowser
from werkzeug.serving import make_server
from app import app

if __name__ == '__main__':
    with make_server('127.0.0.1',0,app) as server:
        url=f'http://127.0.0.1:{server.server_port}/'
        print('Smart Excel Cleaner is running at',url,flush=True)
        Timer(0.5,webbrowser.open,args=[url]).start()
        server.serve_forever()
