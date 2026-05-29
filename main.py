from flask import Flask, request, jsonify
from flask_socketio import SocketIO, emit
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret_key'
socketio = SocketIO(app)

class ChatRoom:
    def __init__(self):
        self.users = {}
        self.messages = []

    def add_user(self, user_id, username):
        self.users[user_id] = username

    def remove_user(self, user_id):
        if user_id in self.users:
            del self.users[user_id]

    def add_message(self, user_id, message):
        self.messages.append({
            'user_id': user_id,
            'username': self.users[user_id],
            'message': message,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })

chat_room = ChatRoom()

@app.route('/login', methods=['POST'])
def login():
    user_id = request.json['user_id']
    username = request.json['username']
    chat_room.add_user(user_id, username)
    return jsonify({'success': True})

@app.route('/logout', methods=['POST'])
def logout():
    user_id = request.json['user_id']
    chat_room.remove_user(user_id)
    return jsonify({'success': True})

@socketio.on('connect')
def connect():
    emit('connect', {'success': True})

@socketio.on('disconnect')
def disconnect():
    emit('disconnect', {'success': True})

@socketio.on('send_message')
def send_message(message):
    user_id = request.sid
    chat_room.add_message(user_id, message)
    emit('new_message', {
        'user_id': user_id,
        'username': chat_room.users[user_id],
        'message': message,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }, broadcast=True)

@socketio.on('get_messages')
def get_messages():
    emit('messages', chat_room.messages)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000)