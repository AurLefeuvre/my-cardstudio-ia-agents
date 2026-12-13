"""
This file is used to create the root agent for the application.
It is used by the adk web to start the application.
- To run the application: poetry run adk web
"""

from google.adk.agents import Agent

from app.agents.router_agent import create_router_agent

root_agent: Agent = create_router_agent()
