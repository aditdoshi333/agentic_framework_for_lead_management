# contextManager.py - Simplified for Lead Management

import networkx as nx
import json
import time
from datetime import datetime
from pathlib import Path
import asyncio
from agentLoop.session_serializer import SessionSerializer
from agentLoop.graph_validator import GraphValidator
from utils.utils import log_step, log_error

class ExecutionContextManager:
    def __init__(self, plan_graph: dict, session_id: str = None, original_query: str = None, file_manifest: list = None, debug_mode: bool = False):
        # Build NetworkX graph
        self.plan_graph = nx.DiGraph()
        
        # Store metadata
        self.plan_graph.graph['session_id'] = session_id or str(int(time.time()))[-8:]
        self.plan_graph.graph['original_query'] = original_query
        self.plan_graph.graph['file_manifest'] = file_manifest or []
        self.plan_graph.graph['created_at'] = datetime.utcnow().isoformat()
        self.plan_graph.graph['status'] = 'running'
        self.plan_graph.graph['output_chain'] = {}  # Store outputs
        
        # Add ROOT node
        self.plan_graph.add_node("ROOT", description="Initial Query", agent="System", status='completed')

        # Build plan DAG
        for node in plan_graph.get("nodes", []):
            self.plan_graph.add_node(node["id"], **node, 
                status='pending', output=None, error=None, cost=0.0,
                start_time=None, end_time=None, execution_time=0.0)
            
        for edge in plan_graph.get("edges", []):
            self.plan_graph.add_edge(edge["source"], edge["target"])

        # Validate graph
        validator = GraphValidator()
        validation_results = validator.validate_execution_graph(self.plan_graph, verbose=not debug_mode)
        if not validation_results["is_valid"]:
            raise ValueError(f"Invalid execution graph: {'; '.join(validation_results['errors'])}")
        
        self.plan_graph.graph['validation_results'] = validation_results
        self.debug_mode = debug_mode

    def get_ready_steps(self):
        """Return steps ready to run"""
        ready = []
        for node_id in self.plan_graph.nodes:
            if node_id == "ROOT":
                continue
                
            node_data = self.plan_graph.nodes[node_id]
            if node_data['status'] == 'pending':
                # Check if all dependencies are completed
                predecessors = list(self.plan_graph.predecessors(node_id))
                if not predecessors:  # No dependencies
                    ready.append(node_id)
                else:
                    # Check if all predecessors are completed
                    all_deps_done = all(
                        self.plan_graph.nodes[pred]['status'] == 'completed'
                        for pred in predecessors
                    )
                    if all_deps_done:
                        ready.append(node_id)
        return ready

    def all_done(self):
        """Check if all steps are completed or failed"""
        for node_id in self.plan_graph.nodes:
            if node_id == "ROOT":
                continue
            status = self.plan_graph.nodes[node_id]['status']
            if status in ['pending', 'running']:
                return False
        return True

    async def mark_done(self, step_id, output=None, cost=None, input_tokens=None, output_tokens=None):
        """Mark step as completed and store output"""
        node_data = self.plan_graph.nodes[step_id]
        
        # Store output in output chain
        if output:
            writes = node_data.get('writes', [])
            output_chain = self.plan_graph.graph['output_chain']
            
            # Store by write keys
            for write_key in writes:
                output_chain[write_key] = output
            
            # Also store by step_id for reference
            output_chain[step_id] = output
        
        # Update node status
        node_data['status'] = 'completed'
        node_data['output'] = output
        node_data['end_time'] = datetime.utcnow().isoformat()
        
        if cost:
            node_data['cost'] = cost
        if input_tokens:
            node_data['input_tokens'] = input_tokens
        if output_tokens:
            node_data['output_tokens'] = output_tokens

    def mark_running(self, step_id):
        """Mark step as running"""
        node_data = self.plan_graph.nodes[step_id]
        node_data['status'] = 'running'
        node_data['start_time'] = datetime.utcnow().isoformat()

    def mark_failed(self, step_id, error_message):
        """Mark step as failed"""
        node_data = self.plan_graph.nodes[step_id]
        node_data['status'] = 'failed'
        node_data['error'] = error_message
        node_data['end_time'] = datetime.utcnow().isoformat()

    def get_step_data(self, step_id):
        """Get step data"""
        return self.plan_graph.nodes[step_id]

    def get_inputs(self, read_keys):
        """Get inputs for a step based on read keys"""
        inputs = {}
        output_chain = self.plan_graph.graph['output_chain']
        
        for read_key in read_keys:
            if read_key in output_chain:
                inputs[read_key] = output_chain[read_key]
        
        return inputs

    def set_multi_mcp(self, multi_mcp):
        """Set the multi_mcp instance"""
        self.multi_mcp = multi_mcp

    def get_session_summary(self):
        """Get a summary of the session"""
        nodes = list(self.plan_graph.nodes(data=True))
        total_nodes = len([n for n in nodes if n[0] != "ROOT"])
        completed = len([n for n in nodes if n[1].get('status') == 'completed' and n[0] != "ROOT"])
        failed = len([n for n in nodes if n[1].get('status') == 'failed'])
        
        return {
            "session_id": self.plan_graph.graph['session_id'],
            "total_steps": total_nodes,
            "completed": completed,
            "failed": failed,
            "status": self.plan_graph.graph.get('status', 'unknown')
        }

    def get_execution_summary(self):
        """Get execution summary for compatibility with output analyzer"""
        nodes = list(self.plan_graph.nodes(data=True))
        total_nodes = len([n for n in nodes if n[0] != "ROOT"])
        completed = len([n for n in nodes if n[1].get('status') == 'completed' and n[0] != "ROOT"])
        failed = len([n for n in nodes if n[1].get('status') == 'failed'])
        
        # Calculate costs and tokens
        total_cost = sum(n[1].get('cost', 0.0) for n in nodes if n[0] != "ROOT")
        total_input_tokens = sum(n[1].get('input_tokens', 0) for n in nodes if n[0] != "ROOT")
        total_output_tokens = sum(n[1].get('output_tokens', 0) for n in nodes if n[0] != "ROOT")
        
        return {
            "session_id": self.plan_graph.graph['session_id'],
            "original_query": self.plan_graph.graph['original_query'],
            "completed_steps": completed,
            "failed_steps": failed,
            "total_steps": total_nodes,
            "total_cost": total_cost,
            "total_input_tokens": total_input_tokens,
            "total_output_tokens": total_output_tokens,
            "output_chain": self.plan_graph.graph['output_chain']
        }
