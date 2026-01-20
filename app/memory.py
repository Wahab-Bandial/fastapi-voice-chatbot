from collections import defaultdict

# In-memory conversation buffer per company_id
conversation_memory = defaultdict(list)

def get_memory(company_id: str):
    return conversation_memory[company_id]

def reset_memory(company_id: str):
    conversation_memory[company_id] = []
