import os
import json
import hashlib
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# path to the JSON storage
DB_PATH = os.path.join('data', 'ledger.json')

# Ensure data directory exists
if not os.path.exists('data'):
    os.makedirs('data')

def get_ledger():
    """Load the full history from the JSON file."""
    if not os.path.exists(DB_PATH):
        return []
    with open(DB_PATH, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_to_ledger(entry):
    """Append a new record to the JSON file."""
    ledger = get_ledger()
    ledger.append(entry)
    with open(DB_PATH, 'w') as f:
        json.dump(ledger, f, indent=4)

def generate_sha256(content):
    """Generate SHA-256 hash for proof content."""
    return hashlib.sha256(content.encode('utf-8')).hexdigest()

@app.route('/')
def index():
    # Sort history by timestamp (newest at bottom for "append-only" look)
    history = get_ledger()
    return render_template('index.html', history=history)

@app.route('/register', methods=['POST'])
def register():
    iid = request.form.get('iid')
    content = request.form.get('content')
    entry_type = request.form.get('type') # 'Idea' or 'Proof'

    if iid and content:
        # Generate Hash
        content_hash = generate_sha256(content)
        
        # Create Record
        record = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "iid": iid,
            "type": entry_type,
            "content": content,
            "sha256": content_hash
        }
        
        save_to_ledger(record)
    
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)