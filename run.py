import os
from dotenv import load_dotenv

load_dotenv()

from backend.app import create_app
from backend.extensions import db
from backend.seeder import seed_tax_obligations

app = create_app()

with app.app_context():
    db.create_all()
    seed_tax_obligations()

if __name__ == '__main__':
    from waitress import serve
    serve(app, host='0.0.0.0', port=5003, threads=4)
