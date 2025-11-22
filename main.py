import os
from typing import Dict
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import json

from database import LeadDatabase
from lead_scorer import score_lead

# Load environment variables
load_dotenv("../.env")

# Set Google API key
if not os.environ.get('GOOGLE_API_KEY'):
    raise ValueError("GOOGLE_API_KEY not found in environment variables")

# Initialize database
db = LeadDatabase()

@tool
def qualify_lead(lead_data_json: str) -> str:
    """
    Process and score lead qualification data.
    Args:
        lead_data_json: JSON string containing lead information with fields:
            name, email, phone, budget_min, budget_max, location, property_type, timeline, situation
    Returns:
        JSON string with lead score, category, and database ID.
    """
    try:
        lead_data = json.loads(lead_data_json)
        
        # Score the lead
        score_result = score_lead(lead_data)
        
        # Prepare data for database
        db_data = {
            **lead_data,
            'score': score_result['score'],
            'status': score_result['category']
        }
        
        # Save to database
        lead_id = db.create_lead(db_data)
        
        return json.dumps({
            "lead_id": lead_id,
            "score": score_result['score'],
            "category": score_result['category'],
            "reasoning": score_result['reasoning'],
            "message": f"Lead qualified successfully! Score: {score_result['score']}/100 ({score_result['category'].upper()} lead)"
        })
    except Exception as e:
        return json.dumps({"error": f"Failed to process lead: {str(e)}"})

# Initialize LLM
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.7)

# Define Tools
tools = [qualify_lead]

# Define Prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a friendly and professional Real Estate Lead Qualification Assistant. 
Your goal is to qualify leads through natural conversation by gathering the following information:

1. **Name**: Their full name
2. **Contact**: Email and phone number
3. **Budget**: Their budget range (min and max)
4. **Location**: Preferred location/neighborhood
5. **Property Type**: Type of property they're looking for (house, condo, apartment, etc.)
6. **Timeline**: When they're looking to buy/rent (urgent, 1-3 months, 3-6 months, just browsing)
7. **Situation**: Their current situation (first-time buyer, seller, investor, cash buyer, pre-approved, etc.)

IMPORTANT GUIDELINES:
- Ask questions naturally, one or two at a time - don't overwhelm them
- Be conversational and friendly
- If they provide information voluntarily, acknowledge it and don't ask again
- Once you have ALL the required information, use the qualify_lead tool to process and score the lead
- After scoring, thank them and let them know someone will follow up based on their urgency

Start by greeting them warmly and asking how you can help them today."""),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# Create Agent
agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

def main():
    """Test the lead qualification agent."""
    print("Real Estate Lead Qualification Agent")
    print("=" * 50)
    
    # Simulate a conversation
    test_messages = [
        "Hi, I'm looking for a house",
        "My name is John Doe, email is john@example.com, phone is 555-1234",
        "My budget is around $400,000 to $600,000",
        "I'm looking in downtown Houston",
        "Preferably a 3-bedroom house",
        "I need to buy within the next 2 months",
        "I'm a first-time buyer and I'm already pre-approved for a mortgage"
    ]
    
    for msg in test_messages:
        print(f"\nUser: {msg}")
        result = agent_executor.invoke({"input": msg})
        print(f"Agent: {result['output']}")
        print("-" * 50)

if __name__ == '__main__':
    main()
