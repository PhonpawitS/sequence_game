from flask import Blueprint, render_template, request

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return render_template('index.html')

@main_bp.route('/game/<room_id>')
def game(room_id):
    username = request.args.get('username', 'Guest')
    return render_template('game.html', room_id=room_id, username=username)