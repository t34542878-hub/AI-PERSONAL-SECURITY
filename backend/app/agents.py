from typing import Dict, List

AGENTS_CATALOG: List[Dict[str, str]] = [
    {"id": "personal_security", "name": "Personal Security Agent", "role": "Threat monitoring, URL & scam triage"},
    {"id": "research", "name": "Research Agent", "role": "Structured summaries and topic synthesis"},
    {"id": "file_management", "name": "File Management Agent", "role": "Organize, deduplicate, and categorize files"},
    {"id": "document_intelligence", "name": "Document Intelligence Agent", "role": "Extract insights from user documents"},
    {"id": "voice_assistant", "name": "Voice Assistant Agent", "role": "Multilingual voice command routing (Tamil-first)"},
    {"id": "automation", "name": "Automation Agent", "role": "Trigger and monitor approved workflows"},
    {"id": "app_integration", "name": "Application Integration Agent", "role": "Manage verified OAuth 2.0 connectors"},
    {"id": "personal_memory", "name": "Personal Memory Agent", "role": "Retrieve and organize permitted user context"},
    {"id": "task_planning", "name": "Task Planning Agent", "role": "Break complex goals into safe steps"},
    {"id": "privacy_guardian", "name": "Privacy Guardian Agent", "role": "Audit permissions and data exposure"},
    {"id": "digital_identity", "name": "Digital Identity Agent", "role": "Monitor potential identity exposure warnings"},
    {"id": "subscription_guardian", "name": "Subscription Guardian Agent", "role": "Analyze renewal terms and billing risk"},
]


def get_agent(agent_id: str) -> Dict[str, str] | None:
    for agent in AGENTS_CATALOG:
        if agent["id"] == agent_id:
            return agent
    return None
