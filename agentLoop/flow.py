# flow.py – SIMPLIFIED Lead Management System

import networkx as nx
import asyncio
from agentLoop.contextManager import ExecutionContextManager
from agentLoop.agents import AgentRunner
from utils.utils import log_step, log_error
import json

class AgentLoop4:
    def __init__(self, multi_mcp, strategy="conservative"):
        self.multi_mcp = multi_mcp
        self.strategy = strategy
        self.agent_runner = AgentRunner(multi_mcp)

    async def run(self, query, file_manifest=None, uploaded_files=None):
        """Simplified run for lead management - no file processing"""
        
        # Phase 1: Planning (Direct to PlannerAgent)
        plan_result = await self.agent_runner.run_agent(
            "PlannerAgent",
            {
                "conversation_query": query,
                "planning_strategy": self.strategy
            }
        )

        if not plan_result["success"]:
            raise RuntimeError(f"Planning failed: {plan_result['error']}")

        # Show PlannerAgent analysis
        if plan_result["success"] and "initial_thoughts" in plan_result["output"]:
            print(f"\n🧠 PLANNER ANALYSIS:")
            print(f"   {plan_result['output']['initial_thoughts']}")
            
            # Show which agent was chosen
            if 'output' in plan_result['output'] and 'plan_graph' in plan_result['output']['output']:
                plan_graph = plan_result['output']['output']['plan_graph']
                if 'nodes' in plan_graph and len(plan_graph['nodes']) > 0:
                    chosen_agent = plan_graph['nodes'][0].get('agent', 'Unknown')
                    print(f"   👉 Routing to: {chosen_agent}")

        # The plan_graph is nested inside output.output due to agent response structure
        agent_output = plan_result['output']
        if 'output' in agent_output and 'plan_graph' in agent_output['output']:
            plan_graph = agent_output["output"]["plan_graph"]
        elif 'plan_graph' in agent_output:
            plan_graph = agent_output["plan_graph"]
        else:
            raise RuntimeError(f"PlannerAgent output missing 'plan_graph' key. Available keys: {list(agent_output.keys())}")
        

        # Phase 2: Simple Execution
        context = ExecutionContextManager(
            plan_graph,
            session_id=None,
            original_query=query,
            file_manifest=[]
        )
        
        context.set_multi_mcp(self.multi_mcp)

        # Phase 3: Execute the plan
        await self._execute_dag(context)
        return context

    async def _execute_dag(self, context):
        """Simplified execution for lead management"""
        max_iterations = 10
        iteration = 0

        while not context.all_done() and iteration < max_iterations:
            iteration += 1
            
            ready_steps = context.get_ready_steps()
            if not ready_steps:
                if any(context.plan_graph.nodes[n]['status'] == 'failed' 
                       for n in context.plan_graph.nodes):
                    break
                await asyncio.sleep(0.3)
                continue

            # Execute steps one by one (simplified)
            for step_id in ready_steps:
                context.mark_running(step_id)
                result = await self._execute_step(step_id, context)
                
                if result["success"]:
                    await context.mark_done(step_id, result["output"])
                else:
                    context.mark_failed(step_id, result["error"])

    async def _execute_step(self, step_id, context):
        """Simplified step execution with clean logs"""
        step_data = context.get_step_data(step_id)
        agent_type = step_data["agent"]
        
        # Get inputs from previous steps
        inputs = context.get_inputs(step_data.get("reads", []))
        
        # Build agent input
        agent_input = {
            "step_id": step_id,
            "agent_prompt": step_data.get("agent_prompt", step_data["description"]),
            "reads": step_data.get("reads", []),
            "writes": step_data.get("writes", []),
            "inputs": inputs,
            "original_query": context.plan_graph.graph['original_query'],
            "session_context": {
                "session_id": context.plan_graph.graph['session_id']
            }
        }

        # Execute agent
        result = await self.agent_runner.run_agent(agent_type, agent_input)
        
        # Show ConversationAgent analysis
        if result["success"] and agent_type == "ConversationAgent" and "initial_thoughts" in result["output"]:
            print(f"\n💭 CONVERSATION ANALYSIS:")
            print(f"   {result['output']['initial_thoughts']}")
            
        return result

