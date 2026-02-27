import os
import json
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'poker-secret-key-change-in-production')

# File paths
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
PLAYERS_FILE = os.path.join(DATA_DIR, 'players.json')
GAMES_FILE = os.path.join(DATA_DIR, 'games.json')
POINTS_SYSTEM_FILE = os.path.join(DATA_DIR, 'points_system.json')
AUTH_FILE = os.path.join(DATA_DIR, 'auth.json')

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)

# Initialize default data files if they don't exist
def init_data_files():
    if not os.path.exists(PLAYERS_FILE):
        with open(PLAYERS_FILE, 'w') as f:
            json.dump([], f)
    
    if not os.path.exists(GAMES_FILE):
        with open(GAMES_FILE, 'w') as f:
            json.dump([], f)
    
    if not os.path.exists(POINTS_SYSTEM_FILE):
        # Default points for first 10 positions
        default_points = {
            "1": 100,
            "2": 80,
            "3": 65,
            "4": 55,
            "5": 45,
            "6": 35,
            "7": 25,
            "8": 20,
            "9": 15,
            "10": 10
        }
        with open(POINTS_SYSTEM_FILE, 'w') as f:
            json.dump(default_points, f, indent=2)
    
    if not os.path.exists(AUTH_FILE):
        # Default password is "poker"
        with open(AUTH_FILE, 'w') as f:
            json.dump({"password": "poker"}, f)

init_data_files()

# Helper functions to read/write JSON
def read_json(filepath):
    with open(filepath, 'r') as f:
        return json.load(f)

def write_json(filepath, data):
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)

# Login decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    return redirect(url_for('leaderboard'))

@app.route('/leaderboard')
def leaderboard():
    players = read_json(PLAYERS_FILE)
    games = read_json(GAMES_FILE)
    points_system = read_json(POINTS_SYSTEM_FILE)
    
    # Calculate total points for each player
    player_points = {player: 0 for player in players}
    
    for game in games:
        for position, player in game['results'].items():
            if position in points_system and player in player_points:
                player_points[player] += points_system[position]
    
    # Sort players by points
    sorted_players = sorted(player_points.items(), key=lambda x: x[1], reverse=True)
    
    # Group games by month
    games_by_month = {}
    for game in games:
        month_key = game['date'][:7]  # YYYY-MM
        if month_key not in games_by_month:
            games_by_month[month_key] = []
        games_by_month[month_key].append(game)
    
    # Format month keys to "YYYY - Month Name"
    month_names = {
        '01': 'January', '02': 'February', '03': 'March', '04': 'April',
        '05': 'May', '06': 'June', '07': 'July', '08': 'August',
        '09': 'September', '10': 'October', '11': 'November', '12': 'December'
    }
    formatted_games_by_month = []
    for month_key, game_list in sorted(games_by_month.items(), reverse=True):
        year, month = month_key.split('-')
        formatted_key = f"{year} - {month_names[month]}"
        formatted_games_by_month.append((formatted_key, game_list))
    
    return render_template('leaderboard.html', 
                         sorted_players=sorted_players,
                         games_by_month=formatted_games_by_month,
                         logged_in=session.get('logged_in', False))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        password = request.form.get('password')
        auth_data = read_json(AUTH_FILE)
        
        if password == auth_data['password']:
            session['logged_in'] = True
            flash('Successfully logged in!', 'success')
            return redirect(url_for('leaderboard'))
        else:
            flash('Invalid password!', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    flash('Successfully logged out!', 'success')
    return redirect(url_for('leaderboard'))

@app.route('/players', methods=['GET', 'POST'])
def manage_players():
    if request.method == 'POST':
        # Require login for any modifications
        if not session.get('logged_in'):
            flash('Please log in to modify players.', 'warning')
            return redirect(url_for('login'))
        action = request.form.get('action')
        players = read_json(PLAYERS_FILE)
        
        if action == 'add':
            new_player = request.form.get('player_name', '').strip()
            if new_player and new_player not in players:
                players.append(new_player)
                write_json(PLAYERS_FILE, sorted(players))
                flash(f'Player "{new_player}" added successfully!', 'success')
            elif new_player in players:
                flash(f'Player "{new_player}" already exists!', 'warning')
            else:
                flash('Please enter a valid player name!', 'danger')
        
        elif action == 'delete':
            player_to_delete = request.form.get('player_name')
            if player_to_delete in players:
                players.remove(player_to_delete)
                write_json(PLAYERS_FILE, players)
                flash(f'Player "{player_to_delete}" deleted successfully!', 'success')
        
        elif action == 'edit':
            old_name = request.form.get('old_name')
            new_name = request.form.get('new_name', '').strip()
            
            if new_name and old_name in players:
                if new_name == old_name:
                    flash('No changes made.', 'info')
                elif new_name in players:
                    flash(f'Player "{new_name}" already exists!', 'warning')
                else:
                    # Update player name in players list
                    players.remove(old_name)
                    players.append(new_name)
                    write_json(PLAYERS_FILE, sorted(players))
                    
                    # Update player name in all games
                    games = read_json(GAMES_FILE)
                    for game in games:
                        for position, player in game['results'].items():
                            if player == old_name:
                                game['results'][position] = new_name
                    write_json(GAMES_FILE, games)
                    
                    flash(f'Player "{old_name}" renamed to "{new_name}" successfully!', 'success')
            else:
                flash('Invalid player name!', 'danger')
        
        return redirect(url_for('manage_players'))
    
    players = read_json(PLAYERS_FILE)
    return render_template('players.html', players=sorted(players), logged_in=session.get('logged_in', False))

@app.route('/games', methods=['GET'])
def manage_games():
    games = read_json(GAMES_FILE)
    # Sort games by date descending
    games_sorted = sorted(games, key=lambda x: x['date'], reverse=True)
    return render_template('games.html', games=games_sorted, logged_in=session.get('logged_in', False))

@app.route('/games/view/<int:game_id>')
def view_game(game_id):
    games = read_json(GAMES_FILE)
    game = next((g for g in games if g['id'] == game_id), None)
    
    if not game:
        flash('Game not found!', 'danger')
        return redirect(url_for('manage_games'))
    
    points_system = read_json(POINTS_SYSTEM_FILE)
    
    return render_template('view_game.html', 
                         game=game,
                         points_system=points_system,
                         logged_in=session.get('logged_in', False))

@app.route('/games/add', methods=['GET', 'POST'])
@login_required
def add_game():
    if request.method == 'POST':
        date = request.form.get('date')
        games = read_json(GAMES_FILE)
        players = read_json(PLAYERS_FILE)
        points_system = read_json(POINTS_SYSTEM_FILE)
        
        # Create new game
        new_game = {
            'id': len(games) + 1,
            'date': date,
            'results': {},
            'rebuys': {}
        }
        
        # Get results and rebuys for each position
        for position in points_system.keys():
            player = request.form.get(f'position_{position}')
            if player and player != '':
                new_game['results'][position] = player
                rebuys = request.form.get(f'rebuys_{position}', '0')
                try:
                    new_game['rebuys'][position] = int(rebuys) if rebuys else 0
                except ValueError:
                    new_game['rebuys'][position] = 0
        
        if new_game['results']:
            games.append(new_game)
            write_json(GAMES_FILE, games)
            flash('Game added successfully!', 'success')
            return redirect(url_for('manage_games'))
        else:
            flash('Please add at least one player result!', 'danger')
    
    players = read_json(PLAYERS_FILE)
    points_system = read_json(POINTS_SYSTEM_FILE)
    today = datetime.now().strftime('%Y-%m-%d')
    
    return render_template('add_game.html', 
                         players=sorted(players), 
                         points_system=points_system,
                         today=today)

@app.route('/games/edit/<int:game_id>', methods=['GET', 'POST'])
@login_required
def edit_game(game_id):
    games = read_json(GAMES_FILE)
    game = next((g for g in games if g['id'] == game_id), None)
    
    if not game:
        flash('Game not found!', 'danger')
        return redirect(url_for('manage_games'))
    
    if request.method == 'POST':
        date = request.form.get('date')
        players = read_json(PLAYERS_FILE)
        points_system = read_json(POINTS_SYSTEM_FILE)
        
        game['date'] = date
        game['results'] = {}
        if 'rebuys' not in game:
            game['rebuys'] = {}
        else:
            game['rebuys'] = {}
        
        # Get results and rebuys for each position
        for position in points_system.keys():
            player = request.form.get(f'position_{position}')
            if player and player != '':
                game['results'][position] = player
                rebuys = request.form.get(f'rebuys_{position}', '0')
                try:
                    game['rebuys'][position] = int(rebuys) if rebuys else 0
                except ValueError:
                    game['rebuys'][position] = 0
        
        write_json(GAMES_FILE, games)
        flash('Game updated successfully!', 'success')
        return redirect(url_for('manage_games'))
    
    players = read_json(PLAYERS_FILE)
    points_system = read_json(POINTS_SYSTEM_FILE)
    
    return render_template('edit_game.html', 
                         game=game,
                         players=sorted(players), 
                         points_system=points_system)

@app.route('/games/delete/<int:game_id>', methods=['POST'])
@login_required
def delete_game(game_id):
    games = read_json(GAMES_FILE)
    games = [g for g in games if g['id'] != game_id]
    write_json(GAMES_FILE, games)
    flash('Game deleted successfully!', 'success')
    return redirect(url_for('manage_games'))

@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'change_password':
            new_password = request.form.get('new_password', '').strip()
            if new_password:
                write_json(AUTH_FILE, {"password": new_password})
                flash('Password changed successfully!', 'success')
            else:
                flash('Please enter a valid password!', 'danger')
        
        elif action == 'update_points':
            points_system = {}
            for i in range(1, 11):
                points_value = request.form.get(f'points_{i}')
                if points_value:
                    points_system[str(i)] = int(points_value)
            
            if len(points_system) == 10:
                write_json(POINTS_SYSTEM_FILE, points_system)
                flash('Points system updated successfully!', 'success')
            else:
                flash('Please enter points for all 10 positions!', 'danger')
        
        return redirect(url_for('settings'))
    
    points_system = read_json(POINTS_SYSTEM_FILE)
    return render_template('settings.html', points_system=points_system, logged_in=session.get('logged_in', False))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
