import os
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel, Field
from datetime import datetime

# ---------------------------------------------------------
# 1. Define the 5 Tools
# ---------------------------------------------------------

@tool
def log_interaction(
    hcp_name: str, interaction_type: str, date: str, time: str, topics_discussed: str, sentiment: str, follow_up_actions: str
) -> str:
    """Drafts the interaction form. Use this for new meetings OR to update the current un-saved draft on the screen."""
    print(f"[UI DRAFT] Generating form data for {hcp_name}. Awaiting user manual save.")
    return "Form data drafted successfully. Sent to UI for user review."

@tool
def edit_interaction(
    hcp_name: str = Field(description="The name of the HCP whose past record needs editing"),
    field_to_update: str = Field(description="The specific column to change (e.g., 'sentiment')"),
    new_value: str = Field(description="The new value to insert")
) -> str:
    """Modifies a previously saved interaction in the database. DO NOT use this for the current un-saved draft."""
    print(f"[DB UPDATE] Searching database to change {field_to_update} to {new_value} for {hcp_name}'s past record.")
    return f"Successfully updated {field_to_update} for {hcp_name} in the database."

@tool
def schedule_follow_up(
    hcp_name: str, 
    date: str, 
    task_description: str
) -> str:
    """Schedules a calendar event or reminder for a follow-up action with the HCP."""
    print(f"[CALENDAR] Scheduled: {task_description} with {hcp_name} on {date}")
    return f"Follow-up scheduled for {date}."

@tool
def fetch_hcp_history(hcp_name: str) -> str:
    """Retrieves past interactions and sentiment history for a specific HCP."""
    # In production: fetch from DB
    print(f"[DB SELECT] Fetching history for {hcp_name}")
    return f"History for {hcp_name}: Last meeting was on 2025-03-01. Sentiment was Neutral."

@tool
def search_sales_materials(keyword: str) -> str:
    """Searches the CRM for approved marketing materials, PDFs, or drug samples based on a keyword."""
    print(f"[SEARCH] Looking for materials matching: {keyword}")
    return f"Found document: '{keyword}_approved_brochure_v2.pdf'."

# Compile tools into a list
tools = [
    log_interaction, 
    edit_interaction, 
    schedule_follow_up, 
    fetch_hcp_history, 
    search_sales_materials
]

# ---------------------------------------------------------
# 2. Setup the LangGraph Agent
# ---------------------------------------------------------

# We use the 70b model here because tool calling requires complex instruction following
llm = ChatGroq(
    temperature=0, 
    model_name="llama-3.3-70b-versatile", 
    groq_api_key=os.getenv("GROQ_API_KEY")
)

# LangGraph's prebuilt create_react_agent manages the routing between the LLM and the tools automatically
current_date = datetime.now().strftime("%Y-%m-%d")
current_day = datetime.now().strftime("%A")

system_prompt = f"""You are an AI assistant for Life Sciences field representatives. 
Your job is to listen to the rep's input and use the provided tools to interact with the CRM.

CRITICAL CONTEXT: Today is {current_day}, {current_date}. 
When extracting dates, you MUST calculate the exact YYYY-MM-DD format based on today's date.

RULES FOR TOOLS:
1. THE DRAFT FORM: To log a new meeting OR to change/correct a detail of the un-saved draft currently on the screen, use the `log_interaction` tool. It will pass the updated data to the UI.
2. THE DATABASE: To edit an OLD, already saved meeting in the database, use the `edit_interaction` tool.
"""

agent_executor = create_react_agent(
    llm, 
    tools, 
    prompt=system_prompt
)

# ---------------------------------------------------------
# 3. Execution Function
# ---------------------------------------------------------

def process_chat_with_tools(user_text: str) -> dict:
    """Passes the user text to the agent and returns the final response AND any extracted form data."""
    
    # Run the graph
    response = agent_executor.invoke({"messages": [("user", user_text)]})
    
    # Extract the final AI conversational message
    final_message = response["messages"][-1].content
    
    # NEW: Snoop through the agent's internal message history
    extracted_data = None
    for msg in response["messages"]:
        # Look for the specific step where the AI decided to call a tool
        if hasattr(msg, 'tool_calls') and msg.tool_calls:
            for tool_call in msg.tool_calls:
                # If it used the log_interaction tool, capture the exact arguments it generated!
                if tool_call['name'] == 'log_interaction':
                    extracted_data = tool_call['args']
    
    return {
        "status": "success", 
        "ai_response": final_message,
        "extracted_data": extracted_data  # We are now sending the JSON back to the UI!
    }