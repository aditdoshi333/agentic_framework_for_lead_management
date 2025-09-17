# main_lead_management.py – Lead Management System Entry Point

from utils.utils import log_step, log_error
import asyncio
import yaml
import json
from dotenv import load_dotenv
from mcp_servers.multiMCP import MultiMCP
from agentLoop.flow import AgentLoop4
from pathlib import Path

BANNER = """
──────────────────────────────────────────────────────
🏢  Nettsplore Lead Management System  🏢
Investment Company Conversation Handler
──────────────────────────────────────────────────────
"""

def load_server_configs():
    """Load MCP server configurations from YAML file"""
    config_path = Path("config/mcp_server_config.yaml")
    if not config_path.exists():
        log_error(f"MCP server config not found: {config_path}")
        return []
    
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)
    
    return config.get("mcp_servers", [])

def get_conversation_json_input():
    """Get conversation JSON input from user"""
    print("💬 Conversation Input Options:")
    print("1. Load from test file")
    print("2. Paste JSON directly")
    print("3. Load from custom file path")
    
    choice = input("Choose option (1-3): ").strip()
    
    if choice == "1":
        # Load from test files
        print("\nAvailable SOP-based test scenarios:")
        print("1. Stage 1: Initial Hello")
        print("2. Stage 2: Investment Interest") 
        print("3. Stage 3: Ready for Documents")
        print("4. Stage 4: Document Follow-up")
        print("5. Stage 5: IIN Process")
        print("6. Stage 6: E-Mandate Setup")
        print("7. Stage 7: Scheme Recommendation & Consultation")
        print("8. Stage 8: Transaction Issue (Insufficient Balance)")
        print("9. Stage 9: NRI Client")
        
        test_choice = input("Choose test scenario (1-9): ").strip()
        
        test_files = {
            "1": "test_data/stage1_initial_hello.json",
            "2": "test_data/stage2_investment_interest.json", 
            "3": "test_data/stage3_ready_for_documents.json",
            "4": "test_data/stage4_document_follow_up.json",
            "5": "test_data/stage5_iin_process.json",
            "6": "test_data/stage6_e_mandate_setup.json",
            "7": "test_data/stage7_scheme_recommendation.json",
            "8": "test_data/stage8_transaction_issue.json",
            "9": "test_data/stage9_nri_client.json"
        }
        
        file_path = test_files.get(test_choice, "test_data/stage1_initial_hello.json")
        if test_choice not in test_files:
            print("Invalid choice, using Stage 1: Initial Hello")
            
        try:
            with open(file_path, "r") as f:
                conversation_data = json.load(f)
            print(f"✅ Loaded: {file_path}")
            return conversation_data
        except Exception as e:
            print(f"❌ Error loading file: {e}")
            return None
            
    elif choice == "2":
        # Direct JSON input
        print("\nPaste your conversation JSON (press Enter twice when done):")
        json_lines = []
        while True:
            line = input()
            if line == "" and len(json_lines) > 0:
                break
            json_lines.append(line)
        
        try:
            json_str = "\n".join(json_lines)
            conversation_data = json.loads(json_str)
            print("✅ Parsed conversation JSON")
            return conversation_data
        except Exception as e:
            print(f"❌ Error parsing JSON: {e}")
            return None
            
    elif choice == "3":
        # Custom file path
        file_path = input("Enter file path: ").strip()
        
        # Strip quotes from drag-and-drop paths
        if file_path.startswith('"') and file_path.endswith('"'):
            file_path = file_path[1:-1]
            
        try:
            with open(file_path, "r") as f:
                conversation_data = json.load(f)
            print(f"✅ Loaded: {file_path}")
            return conversation_data
        except Exception as e:
            print(f"❌ Error loading file: {e}")
            return None
    else:
        print("Invalid choice, please try again")
        return None

async def main():
    load_dotenv()
    print(BANNER)
    
    # Load server configs and initialize MultiMCP
    server_configs = load_server_configs()
    multi_mcp = MultiMCP(server_configs)
    await multi_mcp.initialize()
    
    # Initialize AgentLoop4
    agent_loop = AgentLoop4(multi_mcp)
    
    while True:
        try:
            # Get conversation JSON input
            conversation_data = get_conversation_json_input()
            
            if conversation_data is None:
                print("❌ No valid conversation data provided. Please try again.")
                continue
                
            # Display conversation summary
            print(f"\n📋 Processing Conversation:")
            print(f"   ID: {conversation_data.get('conversation_id', 'N/A')}")
            print(f"   Lead: {conversation_data.get('lead_info', {}).get('name', 'N/A')}")
            print(f"   Messages: {len(conversation_data.get('messages', []))}")
            
            # Check for exit command
            if str(conversation_data).lower() in ['exit', 'quit']:
                break
            
            # Create query from conversation data
            query = f"Process lead management conversation: {json.dumps(conversation_data, indent=2)}"
            
            # Process with AgentLoop4 - CLEAN VERSION
            print(f"\n🔄 Processing...")
            execution_context = await agent_loop.run(query, [], [])
            
            # Extract and display the conversation response cleanly
            output_chain = execution_context.plan_graph.graph.get('output_chain', {})
            
            # Find the conversation response
            for key, value in output_chain.items():
                if isinstance(value, dict) and 'output' in value and isinstance(value['output'], dict):
                    inner_output = value['output']
                    if 'next_response' in inner_output:
                        next_response = inner_output['next_response']
                        
                        print(f"\n🎯 NETTSPLORE RESPONSE:")
                        print("="*50)
                        print(f"💬 {next_response.get('message', 'N/A')}")
                        print("="*50)
                        print(f"📝 Type: {next_response.get('response_type', 'N/A')}")
                        print(f"🏷️  Classification: {next_response.get('lead_classification', 'N/A')}")
                        print(f"⚡ Priority: {next_response.get('priority_level', 'N/A')}")
                        break
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            print("Let's try again...")
        
        # Continue prompt
        cont = input("\nProcess another conversation? (press Enter) or type 'exit': ").strip()
        if cont.lower() in ['exit', 'quit']:
            break

    await multi_mcp.shutdown()

if __name__ == "__main__":
    asyncio.run(main()) 