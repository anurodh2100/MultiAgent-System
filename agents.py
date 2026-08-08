import os
from dotenv import load_dotenv

# from langchain_groq import ChatGroq
from langchain_mistralai import ChatMistralAI

from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate

from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url

load_dotenv()

# model setup
# llm = ChatGroq(
#     model="llama-3.3-70b-versatile",
#     temperature=0
# )
# Model setup
llm = ChatMistralAI(
    model="mistral-medium-3-5",
    temperature=0,
    max_tokens=1000
)

#first agent 
def build_search_agent():
    return create_agent(
        model = llm,
        tools = [web_search]
    )

#2nd agent - reader agent 

def build_reader_agent():
    return create_agent(
        model = llm,
        tools = [scrape_url]
    )


#writer chain - runnables


writer_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are an expert research writer.
Write clear, structured, factual, and insightful research reports.
Use only the information provided in the research.
Do not invent facts or sources.
"""
    ),
    (
        "human",
        """
Write a detailed research report on the topic below.

Topic:
{topic}

Research Gathered:
{research}

Structure the report as:

## Introduction
Give a concise overview and context of the topic.

## Key Findings
Provide a minimum of 3 important findings.
Each finding must be well explained using relevant facts, evidence,
examples, or comparisons from the research.

## Conclusion
Summarize the most important insights without introducing new information.

## Sources
List ALL unique URLs found in the research.

Be detailed, factual, professional, and easy to understand.
"""
    ),
])


writer_chain = writer_prompt | llm | StrOutputParser()


critic_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are a sharp and constructive research critic.
Evaluate the report honestly, strictly, and specifically.
Focus on factual accuracy, completeness, clarity, structure,
source usage, and whether the key findings are properly supported.
"""
    ),
    (
        "human",
        """
Review the research report below.

Report:
{report}

Respond in exactly this format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
...
"""
    ),
])

critic_chain = critic_prompt | llm | StrOutputParser()

#done 