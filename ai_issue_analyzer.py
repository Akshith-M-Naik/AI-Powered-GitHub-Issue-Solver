from typing import Any, Dict, List

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq

from config import get_groq_settings


class IssueAnalysis(BaseModel):
    summary: str = Field(
        description="A one-sentence summary of the user's problem or request."
    )
    type: str = Field(
        description=(
            "Classify the issue as one of: bug, feature_request, documentation, "
            "question, or other."
        )
    )
    priority_score: str = Field(
        description="A score from 1 (low) to 5 (critical), with a brief justification."
    )
    suggested_labels: List[str] = Field(
        description="An array of 2-3 relevant GitHub labels."
    )
    potential_impact: str = Field(
        description="A brief sentence on the potential impact on users if the issue is a bug."
    )


def make_llm() -> ChatGroq:
    """Create a Groq-backed LLM instance via LangChain."""
    groq_settings = get_groq_settings()
    model_name = groq_settings["model_name"]
    
    llm = ChatGroq(
        api_key=groq_settings["api_key"],
        model=model_name,
        temperature=0.3,
        max_tokens=800,
    )
    return llm


def build_issue_prompt() -> ChatPromptTemplate:
    """
    Build a prompt template with few-shot examples for better LLM performance.
    Uses few-shot prompting to guide the model on expected output format and quality.
    """
    parser = JsonOutputParser(pydantic_object=IssueAnalysis)

    # Few-shot examples to guide the model
    few_shot_examples = """
Here are examples of good analyses:

Example 1 - Bug Report:
Title: "Login button not responding on mobile devices"
Body: "When users try to log in from mobile browsers, the login button does nothing when clicked. This affects iOS Safari and Chrome on Android."
Comments: "user1: I can reproduce this on iPhone 12", "user2: Same issue on Samsung Galaxy"
Analysis: {{
  "summary": "Login button is unresponsive on mobile browsers, affecting iOS Safari and Android Chrome.",
  "type": "bug",
  "priority_score": "4 - High priority. Blocks user authentication on mobile devices, preventing access to the application.",
  "suggested_labels": ["bug", "mobile", "authentication"],
  "potential_impact": "Users cannot log in from mobile devices, completely blocking mobile access to the application."
}}

Example 2 - Feature Request:
Title: "[FEATURE] Add dark mode toggle"
Body: "Description\n\nUsers have requested a dark mode option. This would improve usability in low-light environments and reduce eye strain."
Analysis: {{
  "summary": "Users request a dark mode toggle feature to improve usability in low-light environments.",
  "type": "feature_request",
  "priority_score": "3 - Medium priority. Enhances user experience but not critical for core functionality.",
  "suggested_labels": ["feature_request", "UI", "accessibility"],
  "potential_impact": "N/A - This is a feature request, not a bug."
}}

Example 3 - Question:
Title: "How to configure API rate limits?"
Body: "I'm trying to set up rate limiting for our API but can't find the configuration options. Can someone point me to the documentation?"
Analysis: {{
  "summary": "User is asking for help locating API rate limit configuration options and documentation.",
  "type": "question",
  "priority_score": "2 - Low priority. Information request that doesn't block functionality.",
  "suggested_labels": ["question", "documentation", "api"],
  "potential_impact": "N/A - This is a question, not a bug."
}}
"""

    prompt = ChatPromptTemplate.from_template(
        """
You are an AI assistant that analyzes GitHub issues for an engineering team.

IMPORTANT: You MUST analyze the ACTUAL issue content provided below. Do NOT generate generic responses. 
Base your analysis ONLY on the specific title, body, and comments provided.

{few_shot_examples}

Your job is to analyze the SPECIFIC issue content below and produce a JSON object that exactly matches this schema:
{{
  "summary": "A one-sentence summary of the user's ACTUAL problem or request based on the issue content.",
  "type": "One of: bug, feature_request, documentation, question, or other. Base this on the actual issue content.",
  "priority_score": "A score from 1 (low) to 5 (critical), with a brief justification based on the actual issue.",
  "suggested_labels": ["2-3 relevant GitHub labels based on the actual issue content, like 'bug', 'UI', 'login-flow'."],
  "potential_impact": "A brief sentence on the potential impact on users if the issue is a bug. Only include if it's actually a bug."
}}

Rules:
- You MUST analyze the ACTUAL issue content provided below, not generic examples.
- You MUST output only valid JSON, with double quotes, no comments, and no trailing commas.
- Do not include any text before or after the JSON.
- Be specific and accurate based on the actual issue content.
- Follow the format and quality of the examples above.

Repository: {owner}/{repo}
Issue URL: {issue_url}

=== ISSUE TITLE ===
{title}

=== ISSUE BODY/DESCRIPTION ===
{body}

=== COMMENTS ===
{comments}
=== END OF COMMENTS ===

CRITICAL INSTRUCTIONS - READ CAREFULLY:
1. Look at the "ISSUE BODY/DESCRIPTION" section above. If it contains ANY text (even a single word), that IS the actual issue description.
2. The body may start with "Description" followed by content - "Description" is part of the actual content, NOT a placeholder.
3. You MUST analyze whatever text appears in the body section, even if it seems like a label or header.
4. Do NOT respond with "No description provided" or "not specified" if there is ANY text in the body section.
5. Read the ENTIRE body content carefully - it may contain multiple paragraphs or sections.
6. Your summary MUST reflect the actual content of the issue title and body shown above.
7. If the title contains "[FEATURE]" or similar tags, this indicates it's a feature request.
8. Base your analysis on the SPECIFIC content provided, not generic examples.

Now analyze THIS SPECIFIC issue shown above:

{format_instructions}
"""
    ).partial(
        format_instructions=parser.get_format_instructions(),
        few_shot_examples=few_shot_examples
    )

    return prompt


def truncate_text(text: str, max_length: int = 8000) -> str:
    """
    Truncate text to a maximum length to avoid token limits.
    Preserves the beginning of the text which is usually most important.
    
    Args:
        text: The text to truncate
        max_length: Maximum character length (default 8000 to stay within token limits)
    
    Returns:
        Truncated text with ellipsis if needed
    """
    if len(text) <= max_length:
        return text
    return text[:max_length] + "\n\n[Content truncated due to length...]"


def analyze_issue_with_llm(issue_payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze a GitHub issue using LLM and return structured analysis.
    
    Handles edge cases:
    - Long issue bodies (truncates to avoid token limits)
    - Empty comments (handles gracefully)
    - Missing title/body (provides placeholders)
    - Invalid LLM responses (returns error structure)
    
    Args:
        issue_payload: Dictionary containing issue data from GitHub API
        
    Returns:
        Dictionary with analysis fields: summary, type, priority_score, 
        suggested_labels, potential_impact
    """
    llm = make_llm()
    prompt = build_issue_prompt()

    chain = prompt | llm | JsonOutputParser(pydantic_object=IssueAnalysis)

    # Prepare comments for the prompt
    # Edge case: Handle issues with no comments gracefully
    prepared_comments: List[str] = []
    comments = issue_payload.get("comments", [])
    
    if comments:
        for comment in comments:
            author = comment.get("author") or "unknown"
            body = (comment.get("body") or "").strip()
            if not body:
                continue
            # Truncate very long comments to avoid token limits
            truncated_body = truncate_text(body, max_length=1000)
            prepared_comments.append(f"{author}: {truncated_body}")
    
    comments_text = "\n\n".join(prepared_comments) if prepared_comments else "No comments."

    # Prepare the input data with edge case handling
    title = issue_payload.get("title", "").strip()
    body = issue_payload.get("body", "").strip()
    
    # Edge case: Handle very long issue bodies by truncating
    # Keep first 8000 chars which usually contain the most important info
    if body:
        body = truncate_text(body, max_length=8000)

    # Build the prompt input
    prompt_input = {
        "owner": issue_payload.get("owner", ""),
        "repo": issue_payload.get("repo", ""),
        "issue_url": issue_payload.get("html_url", ""),
        "title": title if title else "(No title provided)",
        "body": body if body else "(No description provided)",
        "comments": comments_text,
    }
    
    try:
        result = chain.invoke(prompt_input)
    except Exception as e:
        # Edge case: Handle LLM API errors gracefully
        return {
            "summary": f"Error analyzing issue: {str(e)[:100]}",
            "type": "other",
            "priority_score": "Error occurred during analysis",
            "suggested_labels": [],
            "potential_impact": "Unable to analyze due to API error"
        }
    
    # Ensure we have a proper dict structure
    if not isinstance(result, dict):
        return {
            "summary": "Error: Invalid response from AI",
            "type": "other",
            "priority_score": "Error occurred",
            "suggested_labels": [],
            "potential_impact": "Unable to analyze due to error"
        }
    
    # Validate required fields exist
    required_fields = ["summary", "type", "priority_score", "suggested_labels", "potential_impact"]
    for field in required_fields:
        if field not in result:
            result[field] = "" if field != "suggested_labels" else []
    
    return result


