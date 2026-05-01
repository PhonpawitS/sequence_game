from flask import request
from flask_socketio import emit, join_room
from . import socketio
from .game_logic import rooms, GameRoom

@socketio.on('join')
def handle_join(data):
    room_id = data['room']
    username = data['username']
    join_room(room_id)
    
    if room_id not in rooms:
        rooms[room_id] = GameRoom(room_id)
    
    rooms[room_id].add_player(request.sid, username)
    
    emit('player_list', rooms[room_id].get_public_data(), to=room_id)

@socketio.on('start_game')
def handle_start(data):
    room_id = data['room']
    room = rooms[room_id]
    room.start_game()
    
    # ส่งเลขให้แต่ละคนแบบส่วนตัว
    for sid, p in room.players.items():
        emit('game_started', {'number': p['number']}, to=sid)
    
    emit('update_ui', room.get_public_data(), to=room_id)

@socketio.on('send_clue')
def handle_clue(data):
    room_id = data['room']
    clue = data['clue']
    rooms[room_id].players[request.sid]['clue'] = clue
    emit('update_ui', rooms[room_id].get_public_data(), to=room_id)