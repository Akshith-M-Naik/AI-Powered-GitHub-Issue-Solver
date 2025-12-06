import json
import re
import traceback
from datetime import datetime

import streamlit as st

from ai_issue_analyzer import analyze_issue_with_llm
from github_client import GithubIssueError, fetch_issue_with_comments


st.set_page_config(
    page_title="GitHub Issue AI Assistant",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state for caching and history (must be before any code that uses it)
if "analysis_cache" not in st.session_state:
    st.session_state.analysis_cache = {}
if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []

# Custom CSS for beautiful styling
st.markdown("""
    <style>
    /* Main styling */
    .main {
        padding: 2rem 1rem;
    }
    
    /* Header styling */
    h1 {
        color: #1f2937;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    /* Card styling */
    .issue-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    
    .info-box {
        background: #ffffff;
        padding: 1.25rem;
        border-radius: 8px;
        border-left: 4px solid #3b82f6;
        margin: 0.5rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        border: 1px solid #e5e7eb;
    }
    
    .info-box strong {
        color: #1f2937;
        font-size: 0.9rem;
        display: block;
        margin-bottom: 0.5rem;
    }
    
    .info-box code {
        color: #059669;
        background: #d1fae5;
        font-weight: 600;
        font-size: 0.95rem;
    }
    
    .info-box a {
        color: #2563eb;
        font-weight: 600;
    }
    
    /* Badge styling */
    .badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.875rem;
        font-weight: 600;
        margin: 0.25rem;
    }
    
    .badge-bug {
        background: #fee2e2;
        color: #991b1b;
    }
    
    .badge-feature {
        background: #dbeafe;
        color: #1e40af;
    }
    
    .badge-docs {
        background: #fef3c7;
        color: #92400e;
    }
    
    .badge-question {
        background: #e0e7ff;
        color: #3730a3;
    }
    
    .badge-other {
        background: #f3f4f6;
        color: #374151;
    }
    
    .label-badge {
        background: #e0e7ff;
        color: #4338ca;
        padding: 0.35rem 0.75rem;
        border-radius: 16px;
        font-size: 0.8rem;
        font-weight: 500;
        margin: 0.25rem 0.25rem 0.25rem 0;
        display: inline-block;
    }
    
    /* Priority badge */
    .priority-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 8px;
        font-weight: 600;
        margin-top: 0.5rem;
    }
    
    .priority-1 { background: #d1fae5; color: #065f46; }
    .priority-2 { background: #dbeafe; color: #1e40af; }
    .priority-3 { background: #fef3c7; color: #92400e; }
    .priority-4 { background: #fed7aa; color: #9a3412; }
    .priority-5 { background: #fee2e2; color: #991b1b; }
    
    /* Sidebar styling */
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #f9fafb 0%, #ffffff 100%);
    }
    
    /* Input styling */
    .stTextInput > div > div > input {
        border-radius: 8px;
        border: 2px solid #e5e7eb;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* Button styling */
    .stButton > button {
        width: 100%;
        border-radius: 8px;
        padding: 0.75rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    /* Section headers */
    h2, h3 {
        color: #1f2937;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }
    
    /* Link styling */
    a {
        color: #667eea;
        text-decoration: none;
    }
    
    a:hover {
        text-decoration: underline;
    }
    
    /* Code block styling */
    code {
        background: #f3f4f6;
        padding: 0.2rem 0.4rem;
        border-radius: 4px;
        font-size: 0.9em;
    }
    
    /* Divider */
    .divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, #e5e7eb, transparent);
        margin: 2rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Header section
st.markdown("""
    <div class="issue-card">
        <h1 style="color: white; margin: 0; font-size: 2.5rem;">🔎 The Craft</h1>
        <p style="color: rgba(255, 255, 255, 0.9); font-size: 1.1rem; margin: 0.5rem 0 0 0;">
            AI-Powered GitHub Issue Assistant
        </p>
        <p style="color: rgba(255, 255, 255, 0.8); font-size: 0.95rem; margin-top: 0.5rem;">
            Enter a GitHub repository URL and issue number to get intelligent, structured analysis powered by AI
        </p>
    </div>
""", unsafe_allow_html=True)


with st.sidebar:
    st.markdown("### 📝 Input Parameters")
    st.markdown("---")
    
    repo_url_input = st.text_input(
        "🔗 GitHub Repository URL",
        placeholder="https://github.com/facebook/react",
        help="Enter the full GitHub repository URL"
    )
    
    issue_number_input = st.text_input(
        "🔢 Issue Number",
        placeholder="1234",
        help="Enter the issue number you want to analyze"
    )
    
    st.markdown("---")
    
    analyze_button_pressed = st.button(
        "🚀 Analyze Issue",
        type="primary",
        use_container_width=True
    )
    
    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.markdown("""
    This tool uses AI to analyze GitHub issues and provide:
    - 📋 Structured summaries
    - 🏷️ Issue classification
    - ⚡ Priority scoring
    - 🎯 Label suggestions
    - 📊 Impact assessment
    """)
    
    st.markdown("---")
    
    # Cache management
    st.markdown("### 🗄️ Cache Management")
    if st.button("🗑️ Clear Analysis Cache", use_container_width=True):
        st.session_state.analysis_cache = {}
        st.session_state.analysis_history = []
        st.success("Cache cleared!")
        st.rerun()
    
    st.caption(f"Cached analyses: {len(st.session_state.analysis_cache)}")
    
    # Analysis history
    if st.session_state.analysis_history:
        st.markdown("### 📜 Recent Analyses")
        for idx, item in enumerate(st.session_state.analysis_history[:5]):
            st.caption(f"{idx+1}. {item['repo']} #{item['issue_number']}: {item['title']}")


def parse_issue_number(issue_number_raw: str) -> int:
    cleaned = (issue_number_raw or "").strip()
    if not cleaned:
        raise ValueError("Issue number cannot be empty.")
    try:
        issue_number_int = int(cleaned)
    except ValueError as exc:
        raise ValueError("Issue number must be an integer.") from exc
    if issue_number_int <= 0:
        raise ValueError("Issue number must be a positive integer.")
    return issue_number_int


def get_type_badge_class(issue_type: str) -> str:
    """Return CSS class for issue type badge."""
    type_map = {
        "bug": "badge-bug",
        "feature_request": "badge-feature",
        "documentation": "badge-docs",
        "question": "badge-question",
    }
    return type_map.get(issue_type.lower(), "badge-other")


def extract_priority_number(priority_score: str) -> int:
    """Extract priority number from priority score string."""
    match = re.search(r'\b([1-5])\b', priority_score)
    if match:
        return int(match.group(1))
    return 3  # Default to medium priority


def format_issue_type(issue_type: str) -> str:
    """Format issue type for display."""
    type_map = {
        "bug": "🐛 Bug",
        "feature_request": "✨ Feature Request",
        "documentation": "📚 Documentation",
        "question": "❓ Question",
        "other": "📄 Other",
    }
    return type_map.get(issue_type.lower(), issue_type.title())


def get_cache_key(repo_url: str, issue_number: int) -> str:
    """Generate a cache key for the issue."""
    return f"{repo_url}#{issue_number}"


@st.cache_data(ttl=3600)  # Cache for 1 hour
def cached_analyze_issue(repo_url: str, issue_number: int, issue_data: dict) -> dict:
    """
    Cached wrapper for issue analysis to avoid re-analyzing the same issue.
    Uses Streamlit's caching with 1-hour TTL.
    """
    return analyze_issue_with_llm(issue_data)


analysis_container = st.container()

if analyze_button_pressed:
    with analysis_container:
        if not repo_url_input.strip():
            st.error("Please enter a GitHub repository URL.")
        else:
            try:
                issue_number = parse_issue_number(issue_number_input)
            except ValueError as parse_err:
                st.error(str(parse_err))
            else:
                with st.spinner("🔄 Fetching issue data from GitHub and analyzing with AI... This may take a few moments."):
                    try:
                        # Check cache first
                        cache_key = get_cache_key(repo_url_input, issue_number)
                        cached_result = st.session_state.analysis_cache.get(cache_key)
                        
                        if cached_result:
                            st.info("📦 Using cached analysis result. Clear cache in sidebar to re-analyze.")
                            issue_data = cached_result["issue_data"]
                            analysis = cached_result["analysis"]
                        else:
                            issue_data = fetch_issue_with_comments(
                                repo_url=repo_url_input,
                                issue_number=issue_number,
                            )
                            # Use cached function for LLM analysis
                            analysis = cached_analyze_issue(
                                repo_url_input, 
                                issue_number, 
                                issue_data
                            )
                            # Store in session cache
                            st.session_state.analysis_cache[cache_key] = {
                                "issue_data": issue_data,
                                "analysis": analysis,
                                "timestamp": datetime.now().isoformat()
                            }
                            # Add to history
                            st.session_state.analysis_history.insert(0, {
                                "repo": f"{issue_data['owner']}/{issue_data['repo']}",
                                "issue_number": issue_number,
                                "title": issue_data.get("title", "")[:50],
                                "timestamp": datetime.now().isoformat(),
                                "cache_key": cache_key
                            })
                            # Keep only last 10 in history
                            if len(st.session_state.analysis_history) > 10:
                                st.session_state.analysis_history = st.session_state.analysis_history[:10]
                    except GithubIssueError as gh_err:
                        error_msg = str(gh_err)
                        if "not found" in error_msg.lower():
                            st.error("❌ **Issue Not Found**")
                            st.info(
                                f"Could not find issue #{issue_number} in the repository.\n\n"
                                "**Possible reasons:**\n"
                                "- The issue number is incorrect\n"
                                "- The repository URL is wrong\n"
                                "- The issue is private and you don't have access\n"
                                "- The repository doesn't exist"
                            )
                        elif "unauthorized" in error_msg.lower():
                            st.error("❌ **Authentication Error**")
                            st.info(
                                "GitHub API authentication failed.\n\n"
                                "**Solutions:**\n"
                                "- For public repos: Leave `GITHUB_TOKEN` empty in `.env`\n"
                                "- For private repos: Add a valid `GITHUB_TOKEN` in `.env`\n"
                                "- Check if your token has expired or been revoked"
                            )
                        else:
                            st.error(f"❌ **GitHub API Error**: {error_msg}")
                            st.info("Please check your repository URL and issue number, then try again.")
                    except Exception as generic_err:  # noqa: BLE001
                        error_msg = str(generic_err)
                        if "model_decommissioned" in error_msg or "decommissioned" in error_msg.lower():
                            st.error("❌ **Model Error**: The Groq model you're using has been decommissioned.")
                            st.info(
                                "**Fix**: Update your `.env` file with a current model:\n\n"
                                "```\nGROQ_API_KEY=your_api_key\n"
                                "GROQ_MODEL_NAME=llama-3.1-8b-instant\n"
                                "```\n\n"
                                "Or use `llama-3.3-70b-versatile` if you need a larger model. "
                                "Then restart Streamlit."
                            )
                        elif "GROQ_API_KEY" in error_msg or "api_key" in error_msg.lower():
                            st.error("❌ **API Key Error**")
                            st.info(
                                "Groq API key is missing or invalid.\n\n"
                                "**Fix**: Add your `GROQ_API_KEY` to the `.env` file:\n\n"
                                "```\nGROQ_API_KEY=your_actual_api_key_here\n"
                                "```\n\n"
                                "Get your API key from: https://console.groq.com/"
                            )
                        else:
                            st.error("❌ **Analysis Error**")
                            st.info(
                                "An unexpected error occurred while analyzing the issue.\n\n"
                                "**Try:**\n"
                                "- Check your internet connection\n"
                                "- Verify the repository and issue exist\n"
                                "- Check the terminal for detailed error messages"
                            )
                        # Show full error in expander for debugging
                        with st.expander("🔍 Technical Details (for debugging)"):
                            st.exception(generic_err)
                    else:
                        st.success("✅ Analysis complete!")
                        st.markdown("---")

                        # Issue Overview Section
                        st.markdown("### 📋 Issue Overview")
                        
                        col_info1, col_info2, col_info3 = st.columns(3)
                        with col_info1:
                            st.markdown(f"""
                                <div class="info-box">
                                    <strong style="color: #1f2937; font-size: 0.95rem;">📦 Repository</strong>
                                    <div style="margin-top: 0.5rem;">
                                        <code style="color: #059669; background: #d1fae5; padding: 0.4rem 0.8rem; border-radius: 6px; font-weight: 600; font-size: 0.9rem;">{issue_data['owner']}/{issue_data['repo']}</code>
                                    </div>
                                </div>
                            """, unsafe_allow_html=True)
                        with col_info2:
                            st.markdown(f"""
                                <div class="info-box">
                                    <strong style="color: #1f2937; font-size: 0.95rem;">🔢 Issue Number</strong>
                                    <div style="margin-top: 0.5rem;">
                                        <code style="color: #059669; background: #d1fae5; padding: 0.4rem 0.8rem; border-radius: 6px; font-weight: 600; font-size: 0.9rem;">#{issue_data['issue_number']}</code>
                                    </div>
                                </div>
                            """, unsafe_allow_html=True)
                        with col_info3:
                            if issue_data.get("html_url"):
                                st.markdown(f"""
                                    <div class="info-box">
                                        <strong style="color: #1f2937; font-size: 0.95rem;">🔗 View on GitHub</strong>
                                        <div style="margin-top: 0.5rem;">
                                            <a href="{issue_data['html_url']}" target="_blank" style="color: #2563eb; font-weight: 600; text-decoration: none; font-size: 0.95rem;">Open Issue →</a>
                                        </div>
                                    </div>
                                """, unsafe_allow_html=True)

                        # Issue Details Section (Vertical Layout)
                        with st.container():
                            st.markdown("#### 📝 Issue Title")
                            title = issue_data.get("title") or "_No title_"
                            st.markdown(f"**{title}**")
                            
                            st.markdown("---")
                            
                            st.markdown("#### 📄 Issue Description")
                            body = issue_data.get("body") or "_No description provided_"
                            if body != "_No description provided_":
                                st.markdown(body)
                            else:
                                st.markdown(f"<em style='color: #6b7280;'>{body}</em>", unsafe_allow_html=True)
                        
                        st.markdown("")  # Spacing
                        
                        # AI Analysis Section (Vertical Layout)
                        st.markdown("#### 🤖 AI Analysis")
                        
                        # Summary
                        st.markdown("**📊 Summary**")
                        summary = analysis.get("summary", "")
                        st.info(summary if summary else "No summary available")
                        
                        st.markdown("---")
                        
                        # Type with badge
                        st.markdown("**🏷️ Issue Type**")
                        issue_type = analysis.get("type", "").lower()
                        badge_class = get_type_badge_class(issue_type)
                        formatted_type = format_issue_type(issue_type)
                        st.markdown(f'<span class="badge {badge_class}">{formatted_type}</span>', unsafe_allow_html=True)
                        
                        st.markdown("---")
                        
                        # Priority Score
                        st.markdown("**⚡ Priority Score**")
                        priority_score = analysis.get("priority_score", "")
                        priority_num = extract_priority_number(priority_score)
                        priority_class = f"priority-{priority_num}"
                        
                        st.markdown(f"""
                            <div class="priority-badge {priority_class}">
                                Priority {priority_num}/5
                            </div>
                        """, unsafe_allow_html=True)
                        st.caption(priority_score)
                        
                        st.markdown("---")
                        
                        # Suggested Labels
                        st.markdown("**🎯 Suggested Labels**")
                        labels = analysis.get("suggested_labels") or []
                        if labels:
                            labels_html = " ".join([
                                f'<span class="label-badge">{label}</span>' 
                                for label in labels
                            ])
                            st.markdown(labels_html, unsafe_allow_html=True)
                        else:
                            st.caption("_No labels suggested_")
                        
                        st.markdown("---")
                        
                        # Potential Impact
                        st.markdown("**📊 Potential Impact**")
                        impact = analysis.get("potential_impact", "")
                        if impact:
                            st.warning(impact)
                        else:
                            st.caption("_No impact assessment available_")

                        st.markdown("---")
                        
                        # Action buttons row
                        json_str = json.dumps(analysis, indent=2)
                        col_export, col_spacer = st.columns([1, 5])
                        
                        with col_export:
                            # Export JSON as file
                            st.download_button(
                                label="💾 Download JSON",
                                data=json_str,
                                file_name=f"issue_analysis_{issue_data['owner']}_{issue_data['repo']}_{issue_number}.json",
                                mime="application/json",
                                use_container_width=True,
                                help="Download the analysis as a JSON file"
                            )
                        
                        # Copy-friendly JSON display
                        st.markdown("**📋 Copy JSON** (select and copy the text below):")
                        st.code(json_str, language="json")
                        
                        with st.expander("🔍 View Raw JSON Output"):
                            st.json(analysis)


