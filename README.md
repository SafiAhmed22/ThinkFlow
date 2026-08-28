# Think Flow - AI Assistant Web Application

A comprehensive AI-powered web application that provides multiple intelligent agents to help you analyze, understand, and present information in various formats.

## 🚀 Features

### AI Agents Available:
1. **📄 Summary Agent** - Creates concise summaries of complex topics
2. **🎙️ Podcast Agent** - Generates engaging podcast-style dialogues
3. **🔬 Research Agent** - Finds relevant academic sources and citations
4. **📊 Case Study Agent** - Creates structured case studies
5. **⚖️ Debate Agent** - Generates balanced debate scripts
6. **📋 Report Agent** - Produces professional reports
7. **✨ Fun Facts Agent** - Extracts interesting and surprising facts
8. **🧠 Mindmap Agent** - Creates visual mind maps of concepts
9. **💼 Interview Agent** - Generates interview questions and evaluations
10. **📊 Presentation Agent** - Creates PowerPoint presentations

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.10 or higher
- Google Generative AI API key

### Step 1: Clone or Download
```bash
# If you have the files, navigate to the directory
cd ThinkFlow
```

### Step 2: Install Dependencies
```bash
# Install required packages
pip install -r requirements.txt
```

### Step 3: Configure API Key
1. Get your Google Generative AI API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Open `agents_web.py` and replace the API key:
```python
genai.configure(api_key="YOUR_API_KEY_HERE")
```

### Step 4: Run the Application
```bash
python app.py
```

The application will be available at: `http://localhost:5000`

## 📁 Project Structure

```
ThinkFlow/
├── app.py                 # Main Flask application
├── agents_web.py          # AI agents implementation
├── agents.py              # Original agents (for reference)
├── index.html             # Original frontend (for reference)
├── templates/
│   └── index.html         # Flask template
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── thinkflow_env/        # Virtual environment (if created)
```

## 🎯 Usage

1. **Open the Web Interface**: Navigate to `http://localhost:5000`
2. **Enter Your Query**: Type your question or topic in the text area
3. **Select an Agent**: Click on any of the 10 available AI agents
4. **Get Results**: The agent will process your query and provide formatted output

### Example Queries:
- "Explain quantum computing and its applications"
- "What are the benefits of renewable energy?"
- "How does machine learning work in healthcare?"
- "Discuss the impact of social media on society"

## 🔧 API Endpoints

### POST /api/process
Process a query with a specific agent.

**Request Body:**
```json
{
    "query": "Your question here",
    "agent_type": "summary|podcast|research|casestudy|debate|report|funfact|mindmap|interview|ppt"
}
```

**Response:**
```json
{
    "main_response": "AI-generated response",
    "agent_output": "Formatted output from selected agent"
}
```

### POST /api/generate_ppt
Generate PowerPoint presentation slides.

**Request Body:**
```json
{
    "query": "Your topic for presentation"
}
```

### POST /api/evaluate_interview
Evaluate interview answers.

**Request Body:**
```json
{
    "text": "Source text",
    "qna": "Question and answer pairs"
}
```

## 🎨 Customization

### Adding New Agents
1. Create a new function in `agents_web.py`
2. Add the agent to the Flask route in `app.py`
3. Update the frontend in `templates/index.html`

### Styling
The application uses modern CSS with a clean, professional design. You can customize the styles in the `<style>` section of `templates/index.html`.

## 🚨 Troubleshooting

### Common Issues:

1. **API Key Error**: Make sure you've set a valid Google Generative AI API key
2. **Import Errors**: Ensure all dependencies are installed with `pip install -r requirements.txt`
3. **Port Already in Use**: Change the port in `app.py` if 5000 is occupied
4. **Memory Issues**: For large queries, the application may take longer to process

### Getting Help:
- Check the console output for error messages
- Ensure your internet connection is stable (required for AI API calls)
- Verify your API key has sufficient quota

## 🔒 Security Notes

- Keep your API key secure and never commit it to version control
- The application runs in debug mode by default - change this for production
- Consider adding authentication for production deployment

## 📈 Performance

- The application processes requests asynchronously
- Response times depend on query complexity and API response times
- Large presentations may take longer to generate

## 🤝 Contributing

Feel free to enhance the application by:
- Adding new AI agents
- Improving the user interface
- Adding new output formats
- Optimizing performance

## 📄 License

This project is for educational and personal use. Please respect Google's API terms of service when using the Generative AI features.

---

**Enjoy exploring with Think Flow! 🧠✨**
