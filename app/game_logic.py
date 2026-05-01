import random

class GameRoom:
    def __init__(self, room_id):
        self.room_id = room_id
        self.players = {}  # { sid: { 'name': str, 'number': int, 'clue': str } }
        self.is_started = False

    def add_player(self, sid, name):
        self.players[sid] = {'name': name, 'number': 0, 'clue': ''}

    def start_game(self):
        self.is_started = True
        nums = random.sample(range(1, 51), len(self.players))
        for i, sid in enumerate(self.players):
            self.players[sid]['number'] = nums[i]
            self.players[sid]['clue'] = ''

    def get_public_data(self):
        # ข้อมูลที่ทุกคนเห็นได้ (ชื่อและคำใบ้ แต่ไม่เห็นเลข)
        return {sid: {'name': p['name'], 'clue': p['clue']} for sid, p in self.players.items()}

# เก็บสถานะทุกห้องไว้ใน Memory
rooms = {}