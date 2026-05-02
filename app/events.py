from flask import request
from flask_socketio import emit, join_room
from . import socketio
from .game_logic import rooms, GameRoom

@socketio.on('disconnect')
def handle_disconnect():
    for room_id, room in list(rooms.items()):
        if request.sid not in room.players:
            continue
        was_host = (request.sid == room.host_sid)
        room.remove_player(request.sid)
        if not room.players:
            del rooms[room_id]
        else:
            if was_host:
                new_host = room.host_sid
                emit('room_info', {'host_sid': new_host, 'my_sid': new_host}, to=new_host)
            emit('player_list', room.get_public_data(), to=room_id)
            emit('topic_status', room.get_topic_status(), to=room_id)
        break

@socketio.on('join')
def handle_join(data):
    room_id = data['room']
    username = data['username']
    join_room(room_id)

    if room_id not in rooms:
        rooms[room_id] = GameRoom(room_id)

    rooms[room_id].add_player(request.sid, username)
    room = rooms[room_id]

    emit('room_info', {'host_sid': room.host_sid, 'my_sid': request.sid}, to=request.sid)
    emit('player_list', room.get_public_data(), to=room_id)
    emit('topic_status', room.get_topic_status(), to=room_id)

@socketio.on('submit_topic')
def handle_topic(data):
    room_id = data['room']
    rooms[room_id].submit_topic(request.sid, data['topic'])
    emit('topic_status', rooms[room_id].get_topic_status(), to=room_id)

@socketio.on('start_game')
def handle_start(data):
    room_id = data['room']
    room = rooms[room_id]
    if not room.start_game(request.sid):
        return
    for sid, p in room.players.items():
        emit('game_started', {
            'number': p['number'],
            'topic': room.game_topic,
            'topic_author': room.topic_author,
            'round': room.current_round,
            'total_rounds': len(room.all_topics),
            'force_end_used': sid in room.force_end_used,
        }, to=sid)
    emit('update_ui', room.get_public_data(), to=room_id)

@socketio.on('send_clue')
def handle_clue(data):
    room_id = data['room']
    room = rooms[room_id]
    room.players[request.sid]['clue'] = data['clue']
    emit('update_ui', room.get_public_data(), to=room_id)
    emit('node_update', {
        'sid': request.sid,
        'name': room.players[request.sid]['name'],
        'clue': data['clue'],
        'round': room.current_round,
    }, to=room_id)

@socketio.on('move_node')
def handle_move_node(data):
    room_id = data['room']
    room = rooms[room_id]
    room.move_node(data['sid'], data['x'], data['y'])
    emit('node_moved', {'sid': data['sid'], 'x': data['x'], 'y': data['y']}, to=room_id)

@socketio.on('confirm_order')
def handle_confirm(data):
    room_id = data['room']
    room = rooms[room_id]
    room.confirm(request.sid)
    emit('update_ui', room.get_public_data(), to=room_id)

    if room.all_confirmed() and not room.round_finished:
        round_score = room.finish_round()
        emit('round_over', {
            'reveal': room.get_ordered_reveal(),
            'round_score': round_score,
            'total_score': room.total_score,
            'round': room.current_round,
            'total_rounds': len(room.all_topics),
            'round_scores': room.round_scores,
            'topic': room.game_topic,
            'is_last': room.is_last_round(),
        }, to=room_id)

@socketio.on('next_round')
def handle_next_round(data):
    room_id = data['room']
    room = rooms[room_id]
    if not room.next_round(request.sid):
        return
    for sid, p in room.players.items():
        emit('round_started', {
            'number': p['number'],
            'topic': room.game_topic,
            'topic_author': room.topic_author,
            'round': room.current_round,
            'total_rounds': len(room.all_topics),
            'force_end_used': sid in room.force_end_used,
        }, to=sid)
    emit('update_ui', room.get_public_data(), to=room_id)

@socketio.on('force_end_round')
def handle_force_end(data):
    room_id = data['room']
    room = rooms[room_id]
    if room.round_finished or request.sid in room.force_end_used:
        return
    room.force_end_used.add(request.sid)
    round_score = room.finish_round()
    emit('round_over', {
        'reveal': room.get_ordered_reveal(),
        'round_score': round_score,
        'total_score': room.total_score,
        'round': room.current_round,
        'total_rounds': len(room.all_topics),
        'round_scores': room.round_scores,
        'topic': room.game_topic,
        'is_last': room.is_last_round(),
    }, to=room_id)

@socketio.on('kick_player')
def handle_kick(data):
    room_id = data['room']
    room = rooms[room_id]
    if request.sid != room.host_sid:
        return
    target_sid = data['target_sid']
    if target_sid == room.host_sid:
        return
    emit('kicked', {}, to=target_sid)
    room.remove_player(target_sid)
    emit('player_list', room.get_public_data(), to=room_id)
    emit('topic_status', room.get_topic_status(), to=room_id)

@socketio.on('return_to_lobby')
def handle_return_to_lobby(data):
    room_id = data['room']
    room = rooms[room_id]
    if request.sid != room.host_sid:
        return
    room.reset_room()
    emit('lobby_reset', {'host_sid': room.host_sid}, to=room_id)
    emit('player_list', room.get_public_data(), to=room_id)
    emit('topic_status', room.get_topic_status(), to=room_id)

@socketio.on('cursor_move')
def handle_cursor_move(data):
    room_id = data['room']
    room = rooms.get(room_id)
    if not room or request.sid not in room.players:
        return
    emit('cursor_moved', {
        'sid': request.sid,
        'name': room.players[request.sid]['name'],
        'x_pct': data['x_pct'],
        'y_pct': data['y_pct'],
    }, to=room_id, include_self=False)

@socketio.on('show_summary')
def handle_show_summary(data):
    room_id = data['room']
    room = rooms[room_id]
    if request.sid != room.host_sid:
        return
    emit('show_summary', {
        'round_scores': room.round_scores,
        'total_score': room.total_score,
        'max_score': len(room.players) * len(room.all_topics),
    }, to=room_id)
