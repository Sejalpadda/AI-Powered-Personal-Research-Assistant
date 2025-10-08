from agent import run_agent
from utils.db_utils import init_db

if __name__ == "__main__":
    print("🔹 Personal Research Agent 🔹")
    init_db()
    topic = input("Enter your research topic: ")
    run_agent(topic)
