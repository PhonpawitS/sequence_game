from app import create_app, socketio

app = create_app()

if __name__ == '__main__':
    # สำหรับรันบนเครื่องตัวเอง (Local)
    socketio.run(app, debug=True)