"""
Application entry point.
Secure Flask Application for Globex Corporation
CCT College Dublin - Secure Programming CA2
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.app_factory import create_app
from src.extensions import db

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("Database initialized successfully!")

    print("Starting Flask application...")
    print("Access the application at: http://localhost:5001")
    app.run(debug=True, host="0.0.0.0", port=5001)
