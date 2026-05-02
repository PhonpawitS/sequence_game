import random

class GameRoom:
    def __init__(self, room_id):
        self.room_id = room_id
        self.players = {}
        self.is_started = False
        self.host_sid = None

        # Topic & round state
        self.all_topics = []        # [(author_sid_or_None, topic_text), ...]
        self.current_round = 0
        self.game_topic = None
        self.topic_author = None
        self.round_scores = []
        self.total_score = 0

        # Per-round ordering
        self.shared_order = []
        self.node_positions = {}    # {player_sid: {x, y}} — canvas positions
        self.force_end_used = set()
        self.round_finished = False

    # ── Lobby ──────────────────────────────────────────────────

    def add_player(self, sid, name):
        if not self.players:
            self.host_sid = sid
        self.players[sid] = {
            'name': name, 'number': 0, 'clue': '',
            'suggested_topic': '', 'has_confirmed': False
        }

    def submit_topic(self, sid, topic):
        self.players[sid]['suggested_topic'] = topic.strip()

    def remove_player(self, sid):
        if sid not in self.players:
            return
        del self.players[sid]
        if sid == self.host_sid and self.players:
            self.host_sid = next(iter(self.players))
        self.node_positions.pop(sid, None)
        if sid in self.shared_order:
            self.shared_order.remove(sid)

    # ── Game start & rounds ────────────────────────────────────

    def start_game(self, requester_sid):
        if requester_sid != self.host_sid:
            return False
        topics = [(sid, p['suggested_topic'])
                  for sid, p in self.players.items() if p['suggested_topic']]
        random.shuffle(topics)
        self.all_topics = topics if topics else [(None, 'ไม่มีหัวข้อ')]
        self.current_round = 0
        self.round_scores = []
        self.total_score = 0
        self.is_started = True
        self._setup_round()
        return True

    def _setup_round(self):
        author_sid, topic = self.all_topics[self.current_round]
        self.game_topic = topic
        self.topic_author = (self.players[author_sid]['name']
                             if author_sid and author_sid in self.players else None)
        nums = random.sample(range(1, 51), len(self.players))
        for i, sid in enumerate(self.players):
            self.players[sid]['number'] = nums[i]
            self.players[sid]['clue'] = ''
            self.players[sid]['has_confirmed'] = False
        self.shared_order = list(self.players.keys())
        self.node_positions = {}
        self.round_finished = False

    def next_round(self, requester_sid):
        if requester_sid != self.host_sid:
            return False
        if self.current_round >= len(self.all_topics) - 1:
            return False
        self.current_round += 1
        self._setup_round()
        return True

    def is_last_round(self):
        return self.current_round >= len(self.all_topics) - 1

    def reset_room(self):
        for p in self.players.values():
            p['number'] = 0
            p['clue'] = ''
            p['suggested_topic'] = ''
            p['has_confirmed'] = False
        self.is_started = False
        self.all_topics = []
        self.current_round = 0
        self.game_topic = None
        self.topic_author = None
        self.round_scores = []
        self.total_score = 0
        self.shared_order = list(self.players.keys())
        self.node_positions = {}
        self.force_end_used = set()
        self.round_finished = False

    # ── Canvas ordering ────────────────────────────────────────

    def move_node(self, node_sid, x, y):
        self.node_positions[node_sid] = {'x': x, 'y': y}
        positioned = sorted(
            [(sid, pos['x']) for sid, pos in self.node_positions.items() if sid in self.players],
            key=lambda t: t[1]
        )
        unpositioned = [sid for sid in self.players if sid not in self.node_positions]
        self.shared_order = [sid for sid, _ in positioned] + unpositioned

    # ── Confirm & scoring ──────────────────────────────────────

    def confirm(self, sid):
        self.players[sid]['has_confirmed'] = True

    def all_confirmed(self):
        return len(self.players) > 0 and all(p['has_confirmed'] for p in self.players.values())

    def finish_round(self):
        self.round_finished = True
        ordered = self.get_ordered_reveal()
        run = 1
        for i in range(1, len(ordered)):
            if ordered[i]['number'] > ordered[i - 1]['number']:
                run += 1
            else:
                run = 1   # break resets run to 1
        score = run if ordered else 0
        self.round_scores.append(score)
        self.total_score += score
        return score

    # ── Data helpers ───────────────────────────────────────────

    def get_ordered_reveal(self):
        """Players in shared_order with actual numbers — used for reveal animation."""
        return [
            {'sid': sid,
             'name': self.players[sid]['name'],
             'number': self.players[sid]['number'],
             'clue': self.players[sid]['clue']}
            for sid in self.shared_order if sid in self.players
        ]

    def get_topic_status(self):
        return {
            sid: {'name': p['name'], 'has_topic': bool(p['suggested_topic'])}
            for sid, p in self.players.items()
        }

    def get_public_data(self):
        return {
            sid: {
                'name': p['name'],
                'clue': p['clue'],
                'is_host': sid == self.host_sid,
                'has_confirmed': p['has_confirmed']
            }
            for sid, p in self.players.items()
        }

rooms = {}
