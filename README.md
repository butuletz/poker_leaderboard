# POKER Leaderboard Web App

A Flask-based web application for tracking points in monthly poker games throughout the year.

## Features

- **Public Leaderboard**: Anyone can view the annual leaderboard and game history
- **Player Management**: Add and remove players (admin only)
- **Game Management**: Add, edit, and delete game results (admin only)
- **Flexible Points System**: Configurable points for top 10 positions (admin only)
- **Monthly Tracking**: Games organized by month with support for multiple games per month
- **Secure Authentication**: Password-protected admin access
- **Bootstrap UI**: Clean, responsive design using Bootstrap 5

## Installation

1. **Navigate to the POKER directory:**
   ```bash
   cd POKER
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Run the application:**
   ```bash
   python app.py
   ```

2. **Access the web app:**
   - Open your browser and navigate to `http://localhost:5000`
   - The leaderboard is accessible to everyone
   - Click "Login" to access admin features

3. **Default Admin Password:**
   - Password: `poker`
   - Change this immediately after first login via Settings

## Admin Features

After logging in, you can:

- **Manage Players**: Add new players or remove existing ones
- **Manage Games**: Add new game results, edit past games, or delete games
- **Configure Points**: Customize the point values for each position (1st through 10th)
- **Change Password**: Update the admin password for security

## Data Storage

All data is stored in JSON files in the `data/` directory:

- `players.json` - List of all players
- `games.json` - All game results
- `points_system.json` - Points awarded for each position (1-10)
- `auth.json` - Admin password

**Note:** The data directory and files are created automatically on first run.

## Default Points System

- 1st Place: 100 points
- 2nd Place: 80 points
- 3rd Place: 65 points
- 4th Place: 55 points
- 5th Place: 45 points
- 6th Place: 35 points
- 7th Place: 25 points
- 8th Place: 20 points
- 9th Place: 15 points
- 10th Place: 10 points

These can be customized in the Settings page.

## Project Structure

```
POKER/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── data/                  # Data directory (auto-created)
│   ├── players.json
│   ├── games.json
│   ├── points_system.json
│   └── auth.json
└── templates/             # HTML templates
    ├── base.html
    ├── leaderboard.html
    ├── login.html
    ├── players.html
    ├── games.html
    ├── add_game.html
    ├── edit_game.html
    └── settings.html
```

## Security Notes

- Change the default password immediately after first use
- For production use, set a proper `FLASK_SECRET_KEY` environment variable
- Consider adding HTTPS in production environments
- The default configuration is suitable for local/development use

## Customization

You can customize the application by:

1. Modifying the points system through the Settings page
2. Editing templates in the `templates/` directory for UI changes
3. Changing the Flask secret key via environment variable `FLASK_SECRET_KEY`

## Requirements

- Python 3.7+
- Flask 3.0.0
- Werkzeug 3.0.1

## License

This project is provided as-is for personal use.
