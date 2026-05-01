sequence-game/
├── app/
│   ├── __init__.py           # จุดเริ่มต้นของแอปและตั้งค่า SocketIO
│   ├── routes.py             # จัดการ HTTP Routes (หน้าแรก, หน้าสร้างห้อง)
│   ├── events.py             # หัวใจหลัก: จัดการ Game Logic ผ่าน SocketIO (Join, Start, Guess)
│   ├── game_logic.py         # คลาสหรือฟังก์ชันสำหรับจัดการสถานะเกม (สุ่มเลข, เช็คคะแนน)
│   ├── static/               # เก็บไฟล์นิ่งๆ
│   │   ├── css/
│   │   │   └── style.css
│   │   └── js/
│   │       ├── socket_handler.js  # แยก JS ที่จัดการ SocketIO ออกมา
│   │       └── game_ui.js         # จัดการการแสดงผลบนหน้าจอ (DOM)
│   └── templates/            # เก็บไฟล์ HTML
│       ├── base.html         # โครงหลักของเว็บ
│       ├── index.html        # หน้า Lobby / สร้างห้อง
│       └── game.html         # หน้ากระดานเกมหลัก
├── requirements.txt          # รายการ Library (Flask, Flask-SocketIO, etc.)
├── config.py                 # เก็บ Config เช่น Secret Key
└── run.py                    # ไฟล์สำหรับสั่งรันโปรเจกต์