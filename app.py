from flask import Flask, render_template, request, jsonify, send_file
import os
import json
import re
import time
import uuid
import sqlite3
from agents_web import (
    ask_gemini, summarize_text, generate_podcast, find_research_sources,
    generate_case_study, generate_debate, generate_report, generate_fun_facts,
    create_mindmap_content, parse_mindmap_structure, create_mindmap_visualization,
    generate_questions, evaluate_answers, PowerPointAgent,
    generate_quiz_questions, evaluate_quiz_answers
)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Create necessary directories
os.makedirs('static', exist_ok=True)
os.makedirs('templates', exist_ok=True)
os.makedirs('uploads', exist_ok=True)
os.makedirs('downloads', exist_ok=True)

# Initialize SQLite DB for chatbot/auth
DB_PATH = 'thinkflow.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        token TEXT
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS chat_sessions (
        session_id TEXT PRIMARY KEY,
        user_id INTEGER,
        name TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT,
        role TEXT,
        message TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS session_summary (
        session_id TEXT PRIMARY KEY,
        summary TEXT
    )
    """)
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/process', methods=['POST'])
def process_request():
    try:
        if request.content_type and 'multipart/form-data' in request.content_type:
            # Support optional file upload via /api/process too
            query = request.form.get('query', '')
            agent_type = request.form.get('agent_type', '')
            upload = request.files.get('file')
            saved_path = None
            if upload:
                filename = re.sub(r'[^\w\.-]', '_', upload.filename or 'upload')
                saved_path = os.path.join('uploads', filename)
                upload.save(saved_path)
        else:
            data = request.get_json()
            query = data.get('query', '')
            agent_type = data.get('agent_type', '')
            saved_path = data.get('file_path')
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        # Get initial response from main agent
        main_response = ask_gemini(query, file_path=saved_path)
        
        result = {
            'main_response': main_response,
            'agent_output': ''
        }
        
        # Process based on agent type
        if agent_type == 'summary':
            result['agent_output'] = summarize_text(main_response)
        elif agent_type == 'podcast':
            result['agent_output'] = generate_podcast(main_response)
        elif agent_type == 'research':
            result['agent_output'] = find_research_sources(main_response)
        elif agent_type == 'casestudy':
            result['agent_output'] = generate_case_study(main_response)
        elif agent_type == 'debate':
            result['agent_output'] = generate_debate(main_response)
        elif agent_type == 'report':
            result['agent_output'] = generate_report(main_response)
        elif agent_type == 'funfact':
            result['agent_output'] = generate_fun_facts(main_response)
        elif agent_type == 'mindmap':
            mindmap_content = create_mindmap_content(main_response)
            mindmap_dict = parse_mindmap_structure(mindmap_content)
            result['agent_output'] = json.dumps(mindmap_dict, indent=2)
        elif agent_type == 'interview':
            questions = generate_questions(main_response, num_questions=5)
            result['agent_output'] = '\n'.join([f"Q{i+1}: {q}" for i, q in enumerate(questions)])
        elif agent_type == 'quiz':
            questions = generate_quiz_questions(main_response, num_questions=5)
            result['agent_output'] = '\n'.join([f"Q{i+1}: {q}" for i, q in enumerate(questions)])
        elif agent_type == 'ppt':
            # For PowerPoint, we'll generate the content and return a download link
            ppt_agent = PowerPointAgent()
            slides_data = ppt_agent.make_ppt(main_response, slide_count=5)
            if slides_data:
                result['agent_output'] = f"PowerPoint presentation generated with {len(slides_data)} slides. Click download to get your presentation."
                result['slides'] = slides_data
                result['ppt_ready'] = True
            else:
                result['agent_output'] = "Failed to generate PowerPoint presentation."
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate_ppt', methods=['POST'])
def generate_ppt():
    try:
        data = request.get_json()
        query = data.get('query', '')
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        # Get main response
        main_response = ask_gemini(query)
        
        # Generate PowerPoint
        ppt_agent = PowerPointAgent()
        slides_data = ppt_agent.make_ppt(main_response, slide_count=5)
        
        if not slides_data:
            return jsonify({'error': 'Failed to generate slides'}), 500
        
        # For now, we'll just return the slides data
        # In a full implementation, you'd generate the actual PPT file
        return jsonify({
            'success': True,
            'slides': slides_data,
            'message': f'Generated {len(slides_data)} slides successfully'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/evaluate_interview', methods=['POST'])
def evaluate_interview():
    try:
        data = request.get_json()
        text = data.get('text', '')
        qna = data.get('qna', '')
        
        if not text or not qna:
            return jsonify({'error': 'Text and QnA are required'}), 400
        
        evaluation = evaluate_answers(text, qna)
        return jsonify({'evaluation': evaluation})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/evaluate_quiz', methods=['POST'])
def evaluate_quiz():
    try:
        data = request.get_json()
        text = data.get('text', '')
        qna = data.get('qna', '')
        if not text or not qna:
            return jsonify({'error': 'Text and QnA are required'}), 400
        evaluation = evaluate_quiz_answers(text, qna)
        return jsonify({'evaluation': evaluation})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        f = request.files['file']
        if not f.filename:
            return jsonify({'error': 'Empty filename'}), 400
        filename = re.sub(r'[^\w\.-]', '_', f.filename)
        path = os.path.join('uploads', filename)
        f.save(path)
        return jsonify({'success': True, 'file_path': path, 'filename': filename})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ---------------- Chatbot/Auth APIs ----------------

def _get_user_by_token(token):
    if not token:
        return None
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM users WHERE token=?", (token,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None

@app.route('/api/auth/signup', methods=['POST'])
def api_signup():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Username already exists'}), 400

@app.route('/api/auth/login', methods=['POST'])
def api_login():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM users WHERE username=? AND password=?", (username, password))
    row = cur.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'Invalid credentials'}), 401
    token = str(uuid.uuid4())
    cur.execute("UPDATE users SET token=? WHERE user_id=?", (token, row[0]))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'token': token})

@app.route('/api/chat/sessions', methods=['GET'])
def api_list_sessions():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = _get_user_by_token(token)
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT session_id, name, created_at FROM chat_sessions WHERE user_id=? ORDER BY created_at DESC", (user_id,))
    rows = cur.fetchall()
    conn.close()
    return jsonify({'sessions': [{'session_id': s, 'name': n, 'created_at': c} for (s,n,c) in rows]})

@app.route('/api/chat/start', methods=['POST'])
def api_start_chat():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = _get_user_by_token(token)
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json() or {}
    name = data.get('name') or 'Untitled'
    session_id = str(uuid.uuid4())
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("INSERT INTO chat_sessions (session_id, user_id, name) VALUES (?, ?, ?)", (session_id, user_id, name))
    conn.commit()
    conn.close()
    return jsonify({'session_id': session_id, 'name': name})

@app.route('/api/chat/history', methods=['GET'])
def api_chat_history():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = _get_user_by_token(token)
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    session_id = request.args.get('session_id')
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT role, message, created_at FROM chat_history WHERE session_id=? ORDER BY id ASC", (session_id,))
    rows = cur.fetchall()
    conn.close()
    return jsonify({'messages': [{'role': r, 'message': m, 'created_at': c} for (r,m,c) in rows]})

@app.route('/api/chat/send', methods=['POST'])
def api_chat_send():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = _get_user_by_token(token)
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json() or {}
    session_id = data.get('session_id')
    message = data.get('message', '').strip()
    if not session_id or not message:
        return jsonify({'error': 'session_id and message required'}), 400

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    # Save user message
    cur.execute("INSERT INTO chat_history (session_id, role, message) VALUES (?, 'user', ?)", (session_id, message))
    conn.commit()

    # Build simple context from last 20 messages
    cur.execute("SELECT role, message FROM chat_history WHERE session_id=? ORDER BY id DESC LIMIT 20", (session_id,))
    rows = cur.fetchall()
    rows = list(reversed(rows))
    context_text = "\n".join([f"{r}: {m}" for (r,m) in rows])
    prompt = f"Continue the conversation based on the context and the last user message.\n\nContext:\n{context_text}\n\nAssistant:"
    bot_reply = ask_gemini(prompt)

    # Save bot reply
    cur.execute("INSERT INTO chat_history (session_id, role, message) VALUES (?, 'assistant', ?)", (session_id, bot_reply))
    conn.commit()
    conn.close()

    return jsonify({'reply': bot_reply})

@app.route('/api/download_ppt', methods=['POST'])
def download_ppt():
    try:
        data = request.get_json()
        slides_data = data.get('slides', [])
        
        if not slides_data:
            return jsonify({'error': 'No slides data provided'}), 400
        
        # Create PowerPoint agent
        ppt_agent = PowerPointAgent()
        
        # Generate image prompts
        print("Generating image prompts...")
        image_prompts = ppt_agent.generate_image_prompts(slides_data)
        
        # Generate actual images
        print("Generating images...")
        image_paths = ppt_agent.generate_images(image_prompts, output_dir="./slide_images")
        
        # Generate unique filename
        filename = f"thinkflow_presentation_{int(time.time())}.pptx"
        filepath = os.path.join('downloads', filename)
        
        # Ensure downloads directory exists
        os.makedirs('downloads', exist_ok=True)
        
        # Create the presentation with images
        result = ppt_agent.create_presentation(slides_data, images_dir="./slide_images", output_filename=filepath)
        
        if result:
            return send_file(filepath, as_attachment=True, download_name=filename)
        else:
            return jsonify({'error': 'Failed to create presentation'}), 500
    
    except Exception as e:
        print(f"Error in download_ppt: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Failed to create presentation: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
