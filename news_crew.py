"""
Week 4 · Day 4 — Two-Agent Crew for a Tech Newsletter
Social Eagle AI course assignment

A Researcher (with SerperDevTool) finds today's top 5 tech news stories.
A Writer (no tools, cannot search) turns them into a 5-line newsletter:
five headlines, each followed by five sentences of detail, one line each.

The tasks run in order (Process.sequential). The Writer's task gets the
Researcher's output through `context=[research_task]` - it does not
arrive on its own.

Setup (macOS):
    python3.12 -m venv venv
    source venv/bin/activate
    pip install crewai 'crewai[tools]'
    read -s OPENAI_API_KEY && export OPENAI_API_KEY
    read -s SERPER_API_KEY && export SERPER_API_KEY
    export MODEL="openai/gpt-4o-mini"

Run:
    python news_crew.py
"""

import os
import sys
from datetime import date

from crewai import Agent, Task, Crew, Process
from crewai_tools import SerperDevTool

# Optional: if python-dotenv is installed and a .env file exists, load keys
# from it into the environment. Keys are still read from environment
# variables below and are never written in this file.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# --- Both keys come from environment variables -----------------------------
missing = [k for k in ("OPENAI_API_KEY", "SERPER_API_KEY") if not os.getenv(k)]
if missing:
    sys.exit(f"Missing environment variable(s): {', '.join(missing)}. "
             "Set them with: read -s NAME && export NAME")

# 5 stories -> 5 lines in the newsletter (one line per story).
NUM_STORIES = 5

today = date.today().strftime("%d %B %Y")

# --- Tool: only the Researcher gets it -------------------------------------
search_tool = SerperDevTool(n_results=10)

# --- Agent 1: Researcher (can search) --------------------------------------
researcher = Agent(
    role="Tech News Researcher",
    goal=(
        "Find the most important technology news stories published today "
        "and report the verified facts behind each one."
    ),
    backstory=(
        "You are a sharp technology journalist who scans the web every "
        "morning for the stories that matter most. You only report news "
        "from today or the last 24 hours, you prefer reputable outlets, and "
        "you never invent facts. You hand your findings to a newsletter "
        "writer, so you keep them clean, factual and well organised."
    ),
    tools=[search_tool],
    verbose=True,
)

# --- Agent 2: Writer (no tools, cannot search) -----------------------------
writer = Agent(
    role="Tech Newsletter Writer",
    goal=(
        "Turn the researcher's findings into a crisp, accurate 5-line "
        "newsletter that a busy professional can read in one minute."
    ),
    backstory=(
        "You write a daily tech newsletter for busy managers who want the "
        "news without the noise. You cannot search the web, so you rely "
        "only on the research notes handed to you and never add facts of "
        "your own. You write in plain, confident English."
    ),
    tools=[],
    verbose=True,
)

# --- Task 1: research -------------------------------------------------------
research_task = Task(
    description=(
        "Today is {today}. Search the web for today's top {n} technology "
        "news stories (AI, big tech, gadgets, software, startups, cyber "
        "security). Use queries such as 'top tech news today {today}'. "
        "Pick the {n} most important distinct stories from the last 24 hours."
    ),
    expected_output=(
        "A numbered list of exactly {n} stories and nothing else. "
        "Use this exact structure for each story:\n"
        "STORY <number>\n"
        "Headline: <short headline>\n"
        "Source: <outlet name> - <URL>\n"
        "Key facts:\n"
        "- <fact 1: what happened>\n"
        "- <fact 2: who is involved>\n"
        "- <fact 3: key numbers or details>\n"
        "- <fact 4: context or background>\n"
        "- <fact 5: why it matters / what happens next>"
    ),
    agent=researcher,
)

# --- Task 2: write — receives Task 1's output via context ------------------
writing_task = Task(
    description=(
        "Using ONLY the research notes provided to you as context, write "
        "today's tech newsletter dated {today}. Turn each story into one "
        "line: the headline, then five sentences of detail built from that "
        "story's key facts. Do not add any fact that is not in the notes."
    ),
    expected_output=(
        "Exactly 5 lines and nothing else: no title, no introduction, no "
        "sign-off, no blank lines between them. Each line follows this format:\n"
        "<number>. <Headline> - <Sentence 1>. <Sentence 2>. <Sentence 3>. "
        "<Sentence 4>. <Sentence 5>.\n"
        "Each line contains exactly one headline followed by exactly five "
        "sentences of detail about that headline."
    ),
    agent=writer,
    context=[research_task],  # <- hands the Researcher's output to the Writer
)

# --- Crew: sequential process ----------------------------------------------
crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, writing_task],
    process=Process.sequential,
    verbose=True,
)

result = crew.kickoff(inputs={"today": today, "n": NUM_STORIES})

print("\n" + "=" * 60)
print(f"TECH NEWSLETTER - {today}")
print("=" * 60)
print(result)
