# The Craft: AI-Powered GitHub Issue Assistant 

An intelligent web application that analyzes GitHub issues using AI to provide structured summaries, priority scores, and actionable insights. Built as a demonstration of agentic AI thinking, integrating LLMs, APIs, and data processing to solve real-world engineering workflow challenges.

##  Features

### Core Functionality
- **Smart Issue Analysis**: Automatically fetches and analyzes GitHub issues using Large Language Models
- **Structured Output**: Generates JSON-formatted analysis with:
  - One-sentence summary
  - Issue type classification (bug, feature_request, documentation, question, other)
  - Priority score (1-5) with justification
  - Suggested GitHub labels
  - Potential impact assessment
- **Clean UI**: Beautiful, modern Streamlit-based interface with gradient design
- **GitHub Integration**: Fetches issue title, body, and all comments via GitHub API
- **Flexible LLM Backend**: Uses Groq API with LangChain for fast, cost-effective AI processing

### Advanced Features
- **Result Caching**: Automatically caches analysis results to avoid re-analyzing the same issues (1-hour TTL)
- **JSON Export**: Download analysis results as JSON files for offline use or integration
- **Easy Copy**: Copy-friendly JSON display for quick sharing
- **Analysis History**: Track your recent analyses in the sidebar
- **Cache Management**: Clear cache manually when needed
- **Robust Error Handling**: User-friendly error messages with actionable solutions
- **Edge Case Handling**: 
  - Handles very long issue bodies (automatic truncation)
  - Gracefully handles issues with no comments
  - Manages missing titles/bodies
  - Validates LLM responses

### Prompt Engineering Excellence
- **Few-Shot Prompting**: Includes examples to guide the LLM for consistent, high-quality outputs
- **Structured Output Parsing**: Uses Pydantic models with LangChain for reliable JSON generation
- **Context-Aware Analysis**: Analyzes actual issue content, not generic templates

##  Tech Stack

- **Frontend**: Streamlit (rapid UI development)
- **Backend**: Python (FastAPI-ready architecture)
- **AI/LLM**: LangChain + Groq API (fast inference)
- **APIs**: GitHub REST API
- **Caching**: Streamlit's built-in caching with session state
- **Dependencies**: See `requirements.txt`

##  Prerequisites

- Python 3.8 or higher
- Groq API key ([Get one here](https://console.groq.com/))
- (Optional) GitHub Personal Access Token for higher rate limits ([Create one here](https://github.com/settings/tokens))

##  Installation

1. **Clone the repository** (or navigate to the project directory):
   ```bash
   git clone <repository-url>
   cd Git_hub_issue_solver
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**:
   - **Windows (PowerShell)**:
     ```powershell
     .\.venv\Scripts\activate
     ```
   - **Windows (CMD)**:
     ```cmd
     .venv\Scripts\activate.bat
     ```
   - **macOS/Linux**:
     ```bash
     source .venv/bin/activate
     ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

##  Configuration

1. **Create a `.env` file** in the project root directory:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   GROQ_MODEL_NAME=llama-3.1-8b-instant
   GITHUB_TOKEN=your_optional_github_token_here
   ```

2. **Environment Variables**:
   - **`GROQ_API_KEY`** (Required): Your Groq API key for LLM access
   - **`GROQ_MODEL_NAME`** (Optional): Groq model to use. Defaults to `llama-3.1-8b-instant`
     - Common options: `llama-3.1-8b-instant`, `llama-3.3-70b-versatile`
     - Check [Groq Models Documentation](https://console.groq.com/docs/models) for latest available models
   - **`GITHUB_TOKEN`** (Optional): GitHub personal access token for higher API rate limits
     - Leave empty if you only need to access public repositories
     - Recommended for frequent use to avoid rate limiting

##  Usage

1. **Start the Streamlit application**:
   ```bash
   streamlit run app.py
   ```

2. **Open your browser** to the URL shown in the terminal (typically `http://localhost:8501`)

3. **Enter the GitHub repository details**:
   - **Repository URL**: Full GitHub URL (e.g., `https://github.com/facebook/react`)
   - **Issue Number**: The issue number you want to analyze (e.g., `1234`)

4. **Click "Analyze Issue"** and wait for the AI to process the issue

5. **View the results**:
   - **Issue Overview**: Repository info, issue number, title, and description
   - **AI Analysis**: Summary, type classification, priority score, suggested labels, and impact assessment
   - **Actions**: Download JSON or copy the analysis

6. **Use advanced features**:
   - **Caching**: Re-analyzing the same issue uses cached results (faster, saves API calls)
   - **Export**: Download analysis as JSON file
   - **History**: View recent analyses in the sidebar
   - **Cache Management**: Clear cache when needed

## 📁 Project Structure

```
Git_hub_issue_solver/
├── app.py                 # Streamlit frontend application
├── ai_issue_analyzer.py   # LangChain + Groq LLM integration with few-shot prompting
├── github_client.py        # GitHub API client for fetching issues
├── config.py              # Environment variable management
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create this)
└── README.md             # This file
```

##  How It Works

1. **Input**: User provides GitHub repository URL and issue number
2. **GitHub API**: Fetches issue title, body, and all comments
3. **Edge Case Handling**: 
   - Truncates very long bodies (8000 chars) to stay within token limits
   - Handles empty comments gracefully
   - Validates all inputs
4. **Caching Check**: Checks if this issue was analyzed recently (1-hour cache)
5. **LLM Processing**: LangChain processes the issue data using Groq's LLM with few-shot examples
6. **Structured Output**: Returns JSON with analysis fields:
   ```json
   {
     "summary": "Brief summary of the issue",
     "type": "bug|feature_request|documentation|question|other",
     "priority_score": "Score 1-5 with justification",
     "suggested_labels": ["label1", "label2", "label3"],
     "potential_impact": "Impact description if it's a bug"
   }
   ```
7. **Display**: Streamlit renders the analysis in a user-friendly format
8. **Caching**: Stores result for future use

##  Design & Engineering Highlights

### Prompt Engineering
- **Few-Shot Learning**: Includes 3 comprehensive examples showing expected output format
- **Structured Instructions**: Clear, hierarchical instructions for the LLM
- **Context Preservation**: Maintains full issue context including comments
- **Output Validation**: Pydantic models ensure consistent JSON structure

### Code Quality
- **Modular Design**: Separated concerns (UI, LLM, API, config)
- **Type Hints**: Full type annotations for better IDE support and documentation
- **Error Handling**: Comprehensive error handling with user-friendly messages
- **Documentation**: Well-commented code explaining key decisions
- **Edge Cases**: Handles long bodies, empty comments, missing data gracefully

### Performance
- **Caching**: 1-hour TTL cache reduces API calls and improves speed
- **Efficient Processing**: Truncates long content intelligently
- **Streamlit Caching**: Uses `@st.cache_data` for optimal performance

##  Troubleshooting

### Model Decommissioned Error
If you see an error about a decommissioned model:
- Update `GROQ_MODEL_NAME` in your `.env` file to a current model
- Check [Groq Deprecations](https://console.groq.com/docs/deprecations) for recommended replacements
- Restart Streamlit after updating

### GitHub Unauthorized Error
- If using a GitHub token, verify it's valid and has appropriate permissions
- For public repos, you can leave `GITHUB_TOKEN` empty in `.env`
- Ensure your token hasn't expired

### Module Not Found Errors
- Ensure your virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.8+)

### Rate Limiting
- Add a GitHub token to increase rate limits
- Use caching to avoid re-analyzing the same issues
- Wait a few minutes between requests if hitting limits

### Analysis Returns Generic Results
- Check that the issue body actually contains content (not just "Description" header)
- Verify the LLM is receiving the full issue content (check terminal output)
- Try clearing the cache and re-analyzing



## 🚀 Extra Features

Beyond the core requirements, this implementation includes:

1. **Result Caching**: Automatically caches analyses to avoid redundant API calls
2. **JSON Export**: Download analysis results for offline use or integration
3. **Analysis History**: Track your recent analyses in the sidebar
4. **Cache Management**: Manual cache clearing when needed
5. **Enhanced Error Messages**: User-friendly error messages with actionable solutions
6. **Edge Case Handling**: Robust handling of long bodies, empty comments, missing data
7. **Few-Shot Prompting**: Examples in prompt for better LLM performance
8. **Copy-Friendly JSON**: Easy-to-copy JSON display for quick sharing
9. **Session State Management**: Persistent cache and history across page interactions

##  Screenshots

### Sidebar Features
![Sidebar](screenshots/image1.png)
![Sidebar](screenshots/image2.png)
*Cache management and analysis history in the sidebar*

### Analysis Results
![Analysis Results](screenshots/image3.png)
![Analysis Results](screenshots/image4.png)
*Example analysis output with color-coded badges and priority indicators*

### Export & Actions
![Export Features](screenshots/image5.png)
*Download JSON and copy functionality*



##  Contributing

This project was built as a demonstration of agentic AI thinking and integration. Feel free to fork, modify, and extend it for your own needs!

##  License

This project is provided as-is for educational and demonstration purposes.

##  Acknowledgments

- Built with [LangChain](https://www.langchain.com/) for LLM orchestration
- Powered by [Groq](https://groq.com/) for fast LLM inference
- Uses [Streamlit](https://streamlit.io/) for rapid UI development
- Integrates with [GitHub API](https://docs.github.com/en/rest)

---

**Note**: This application is designed for analyzing public GitHub repositories. Ensure you have appropriate permissions when accessing private repositories.
