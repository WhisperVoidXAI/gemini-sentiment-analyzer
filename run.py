"""Development entry point: ``python run.py``.

For production use a WSGI server, e.g. ``gunicorn "sentiment_analyzer:create_app()"``.
"""

import os

from sentiment_analyzer import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=os.getenv("FLASK_DEBUG") == "1")
