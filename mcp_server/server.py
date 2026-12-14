"""Optional MCP server exposing career-analysis tools.

Install the MCP SDK separately with: pip install "mcp[cli]"
Run: python -m mcp_server.server
This server uses the same Hugging Face + LangChain service as FastAPI.
"""
from mcp.server.fastmcp import FastMCP
from backend.services import analyze_job, compare_skills, interview_questions

mcp = FastMCP("AI Job Search Assistant")

@mcp.tool()
def analyze_job_description(job_description: str) -> str:
    """Analyze a job description and extract skills, responsibilities, and keywords."""
    return analyze_job(job_description)

@mcp.tool()
def compare_skill_gap(resume_text: str, job_description: str) -> str:
    """Compare resume skills with job requirements."""
    return compare_skills(resume_text, job_description)

@mcp.tool()
def generate_interview_questions(job_title: str, skills: list[str], level: str = "Fresher") -> str:
    """Generate interview questions for a target role."""
    return interview_questions(job_title, skills, level)

if __name__ == "__main__":
    mcp.run()
