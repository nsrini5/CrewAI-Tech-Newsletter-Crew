# CrewAI Tech Newsletter Crew

Week 4 · Day 4 assignment — Social Eagle AI course.

A two-agent [CrewAI](https://github.com/crewAIInc/crewAI) crew that produces a daily tech newsletter.

| Agent | Tools | Job |
|---|---|---|
| Tech News Researcher | `SerperDevTool` (web search) | Finds today's top tech stories with sources and key facts |
| Tech Newsletter Writer | none — cannot search | Turns the research into a 5-line newsletter |

## How the hand-off works
The crew runs with `process=Process.sequential`. The Writer's task is given
`context=[research_task]`, which passes the Researcher's output into the
Writer's task. The Writer has no tools, so it can only use what it is handed.

The Researcher's `expected_output` is a fixed structure (Headline, Source,
five Key facts per story), so the Writer gets clean notes to work from.

## Output format — "5 lines"
Five lines, one per story: a headline followed by five sentences of detail.

## Setup (macOS)
```bash
python3.12 -m venv venv
source venv/bin/activate
pip install crewai 'crewai[tools]'
read -s OPENAI_API_KEY && export OPENAI_API_KEY
read -s SERPER_API_KEY && export SERPER_API_KEY
export MODEL="openai/gpt-4o-mini"
```

## Run
```bash
python news_crew.py
```

> Both API keys are read from environment variables and are never stored in the code.
