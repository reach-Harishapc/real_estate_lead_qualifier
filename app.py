from flask import Flask, render_template, request, jsonify, session
from main import agent_executor, db
import markdown
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

@app.route('/')
def index():
    """Chat interface for lead qualification."""
    # Initialize session for conversation tracking
    if 'lead_id' not in session:
        session['lead_id'] = None
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """Dashboard showing all leads."""
    leads = db.get_all_leads()
    
    # Calculate statistics
    total = len(leads)
    hot = len([l for l in leads if l['status'] == 'hot'])
    warm = len([l for l in leads if l['status'] == 'warm'])
    cold = len([l for l in leads if l['status'] == 'cold'])
    
    stats = {
        'total': total,
        'hot': hot,
        'warm': warm,
        'cold': cold,
        'hot_percent': round((hot / total * 100) if total > 0 else 0, 1),
        'warm_percent': round((warm / total * 100) if total > 0 else 0, 1),
        'cold_percent': round((cold / total * 100) if total > 0 else 0, 1)
    }
    
    return render_template('dashboard.html', leads=leads, stats=stats)

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat messages."""
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({'error': 'No message provided'}), 400
    
    try:
        # Invoke the agent
        response = agent_executor.invoke({"input": user_message})
        output = response['output']
        
        # Convert Markdown to HTML for better display
        output_html = markdown.markdown(output)
        
        return jsonify({'response': output_html})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5003)
