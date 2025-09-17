import yaml
import json
from pathlib import Path
from typing import Optional, List
from agentLoop.model_manager import ModelManager
from utils.json_parser import parse_llm_json
from utils.utils import log_step, log_error

class AgentRunner:
    def __init__(self, multi_mcp):
        self.multi_mcp = multi_mcp
        
        # Load agent configurations
        config_path = Path("config/agent_config.yaml")
        with open(config_path, "r", encoding="utf-8") as f:
            self.agent_configs = yaml.safe_load(f)["agents"]

    async def run_agent(self, agent_type, input_data):
        """Run a specific agent with the given input data - simplified for lead management"""
        try:
            # Get agent config
            if agent_type not in self.agent_configs:
                return {"success": False, "error": f"Unknown agent: {agent_type}"}
            
            agent_config = self.agent_configs[agent_type]
            
            # Initialize model manager for text-only requests
            model_manager = ModelManager(agent_config.get("model", "gemini-2.0-flash"))

            # Load system prompt
            prompt_file_path = agent_config.get('prompt_file')
            if not prompt_file_path:
                return {"success": False, "error": f"No prompt_file configured for {agent_type}"}
            
            system_prompt_path = Path(prompt_file_path)
            if not system_prompt_path.exists():
                return {"success": False, "error": f"Prompt file not found: {prompt_file_path}"}
                
            with open(system_prompt_path, "r", encoding="utf-8") as f:
                system_prompt = f.read()

            # Build the full prompt
            full_prompt = self._build_prompt(system_prompt, input_data)
            
            # Generate response (text only) 
            response = await model_manager.generate_text(full_prompt)

            # Parse JSON response
            try:
                parsed_output = parse_llm_json(response)
                
                # Add basic metadata
                input_token_count = len(full_prompt.split()) * 1.5
                output_token_count = len(response.split()) * 1.5
                estimated_cost = (input_token_count * 0.00000015) + (output_token_count * 0.0000006)
                
                result_with_metadata = {
                    **parsed_output,
                    "cost": estimated_cost,
                    "input_tokens": input_token_count,
                    "output_tokens": output_token_count,
                    "total_tokens": input_token_count + output_token_count
                }
                
                return {"success": True, "output": result_with_metadata}
                
            except Exception as e:
                # If JSON parsing fails, return raw response
                log_error(f"JSON parsing failed for {agent_type}: {e}")
                return {"success": True, "output": {"response": response}}
            
        except Exception as e:
            log_error(f"Agent {agent_type} failed: {e}")
            return {"success": False, "error": str(e)}

    def _build_prompt(self, system_prompt, input_data):
        """Build the complete prompt from system prompt and input data"""
        # Start with system prompt
        prompt_parts = [system_prompt]
        
        # Add input data context
        if input_data:
            prompt_parts.append("\n--- Input Data ---")
            for key, value in input_data.items():
                if key == 'inputs' and isinstance(value, dict):
                    # Handle graph inputs - Include the actual data from previous nodes
                    prompt_parts.append("\n--- Context from Previous Steps ---")
                    for input_key, input_value in value.items():
                        if isinstance(input_value, (dict, list)):
                            prompt_parts.append(f"{input_key}: {json.dumps(input_value, indent=2)}")
                        else:
                            prompt_parts.append(f"{input_key}: {input_value}")
                else:
                    prompt_parts.append(f"{key}: {value}")
        
        return "\n".join(prompt_parts)