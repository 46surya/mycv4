"""
Live Updater Service
Handles real-time updates and synchronization between LangFlow and PHTN agents.
"""

import asyncio
import json
from typing import Dict, Any, Optional, List
from datetime import datetime

from utils.telemetry import get_logger

logger = get_logger(__name__)

class LiveUpdater:
    """Manages live updates for agents and workflows"""
    
    def __init__(self):
        self.update_queue: asyncio.Queue = asyncio.Queue()
        self.active_updates: Dict[str, dict] = {}
        self.update_subscribers: Dict[str, List[callable]] = {}
        self.is_running = False
        
        logger.info("⚡ Live Updater initialized")
    
    async def start_update_processor(self):
        """Start the update processing loop"""
        if self.is_running:
            logger.warning("Update processor is already running")
            return
        
        self.is_running = True
        logger.info("🔄 Starting update processor")
        
        while self.is_running:
            try:
                # Wait for updates with a timeout to allow graceful shutdown
                try:
                    update = await asyncio.wait_for(self.update_queue.get(), timeout=1.0)
                    await self.process_update(update)
                    self.update_queue.task_done()
                except asyncio.TimeoutError:
                    # Continue the loop - this allows checking if we should stop
                    continue
            except Exception as e:
                logger.error(f"Error processing update: {e}")
                await asyncio.sleep(1)
    
    async def stop_update_processor(self):
        """Stop the update processing loop"""
        logger.info("🛑 Stopping update processor")
        self.is_running = False
    
    async def queue_update(self, update: dict):
        """Queue an update for processing"""
        update["queued_at"] = datetime.now().isoformat()
        await self.update_queue.put(update)
        logger.debug(f"Update queued: {update.get('type', 'unknown')}")
    
    async def process_update(self, update: dict):
        """Process a queued update"""
        update_id = update.get("update_id", f"update_{datetime.now().timestamp()}")
        update_type = update.get("type")
        
        logger.info(f"Processing update: {update_type} (ID: {update_id})")
        
        self.active_updates[update_id] = {
            **update,
            "status": "processing",
            "started_at": datetime.now().isoformat()
        }
        
        try:
            if update_type == "agent_parameter_sync":
                await self.sync_agent_parameters(update)
            elif update_type == "workflow_node_sync":
                await self.sync_workflow_node(update)
            elif update_type == "real_time_execution":
                await self.handle_real_time_execution(update)
            elif update_type == "batch_update":
                await self.handle_batch_update(update)
            elif update_type == "agent_status_sync":
                await self.sync_agent_status(update)
            elif update_type == "workflow_export_sync":
                await self.sync_workflow_export(update)
            else:
                logger.warning(f"Unknown update type: {update_type}")
            
            # Mark as completed
            self.active_updates[update_id]["status"] = "completed"
            self.active_updates[update_id]["completed_at"] = datetime.now().isoformat()
            
            # Notify subscribers
            await self.notify_subscribers(update_type, update)
            
        except Exception as e:
            logger.error(f"Update processing failed: {e}")
            self.active_updates[update_id]["status"] = "failed"
            self.active_updates[update_id]["error"] = str(e)
            self.active_updates[update_id]["failed_at"] = datetime.now().isoformat()
    
    async def sync_agent_parameters(self, update: dict):
        """Sync agent parameters between LangFlow and PHTN"""
        agent_id = update.get("agent_id")
        parameters = update.get("parameters", {})
        
        logger.info(f"Syncing parameters for agent {agent_id}")
        
        # This would integrate with your agent modifier
        from .agent_modifier import HotAgentModifier
        
        modifier = HotAgentModifier()
        result = await modifier.modify_agent(agent_id, {
            "type": "parameter_update",
            "parameters": parameters
        })
        
        logger.info(f"Parameter sync completed for agent {agent_id}: {result}")
    
    async def sync_workflow_node(self, update: dict):
        """Sync workflow node changes"""
        workflow_id = update.get("workflow_id")
        node_id = update.get("node_id")
        node_config = update.get("node_config", {})
        
        logger.info(f"Syncing workflow node {node_id} in workflow {workflow_id}")
        
        # Find agents using this workflow
        from api.langflow_integration.bidirectional_bridge import bridge
        
        affected_agents = bridge.workflow_agents.get(workflow_id, set())
        
        for agent_id in affected_agents:
            try:
                from .agent_modifier import HotAgentModifier
                modifier = HotAgentModifier()
                
                result = await modifier.modify_agent(agent_id, {
                    "type": "workflow_step_update",
                    "step_id": node_id,
                    "step_config": node_config
                })
                
                logger.info(f"Workflow node sync completed for agent {agent_id}")
                
            except Exception as e:
                logger.error(f"Failed to sync workflow node for agent {agent_id}: {e}")
    
    async def handle_real_time_execution(self, update: dict):
        """Handle real-time execution updates"""
        execution_id = update.get("execution_id")
        agent_id = update.get("agent_id")
        execution_data = update.get("execution_data", {})
        
        logger.info(f"Processing real-time execution update for agent {agent_id}")
        
        # Update execution state
        from api.langflow_integration.bidirectional_bridge import bridge
        
        bridge.active_executions[agent_id] = {
            **execution_data,
            "execution_id": execution_id,
            "last_updated": datetime.now().isoformat()
        }
        
        # Broadcast to connected clients
        await bridge.broadcast_to_langflow({
            "type": "execution_update",
            "agent_id": agent_id,
            "execution_id": execution_id,
            "execution_data": execution_data,
            "timestamp": datetime.now().isoformat()
        })
        
        await bridge.broadcast_to_phtn_frontend({
            "type": "execution_update",
            "agent_id": agent_id,
            "execution_id": execution_id,
            "execution_data": execution_data,
            "timestamp": datetime.now().isoformat()
        })
    
    async def handle_batch_update(self, update: dict):
        """Handle batch updates efficiently"""
        updates = update.get("updates", [])
        
        logger.info(f"Processing batch update with {len(updates)} items")
        
        results = []
        for item in updates:
            try:
                # Process each update in the batch
                await self.process_update(item)
                results.append({"status": "success", "update": item})
            except Exception as e:
                logger.error(f"Batch item failed: {e}")
                results.append({"status": "error", "error": str(e), "update": item})
        
        successful = len([r for r in results if r['status'] == 'success'])
        failed = len([r for r in results if r['status'] == 'error'])
        logger.info(f"Batch update completed: {successful} successful, {failed} failed")
    
    async def sync_agent_status(self, update: dict):
        """Sync agent status between systems"""
        agent_id = update.get("agent_id")
        status = update.get("status")
        
        logger.info(f"Syncing status for agent {agent_id}: {status}")
        
        # Update status in bridge
        from api.langflow_integration.bidirectional_bridge import bridge
        
        if agent_id in bridge.active_executions:
            bridge.active_executions[agent_id]["status"] = status
            bridge.active_executions[agent_id]["last_updated"] = datetime.now().isoformat()
        
        # Broadcast status update
        await bridge.broadcast_to_langflow({
            "type": "agent_status_update",
            "agent_id": agent_id,
            "status": status,
            "timestamp": datetime.now().isoformat()
        })
        
        await bridge.broadcast_to_phtn_frontend({
            "type": "agent_status_update",
            "agent_id": agent_id,
            "status": status,
            "timestamp": datetime.now().isoformat()
        })
    
    async def sync_workflow_export(self, update: dict):
        """Sync workflow export between systems"""
        workflow_id = update.get("workflow_id")
        workflow_data = update.get("workflow_data", {})
        
        logger.info(f"Syncing workflow export for {workflow_id}")
        
        # Process workflow export
        from api.langflow_integration.workflow_sync import workflow_sync_manager
        
        try:
            agent_spec = await workflow_sync_manager.import_workflow_to_agent(workflow_data)
            
            # Broadcast export result
            from api.langflow_integration.bidirectional_bridge import bridge
            
            await bridge.broadcast_to_phtn_frontend({
                "type": "workflow_export_completed",
                "workflow_id": workflow_id,
                "agent_specification": agent_spec,
                "timestamp": datetime.now().isoformat()
            })
            
            logger.info(f"Workflow export sync completed for {workflow_id}")
            
        except Exception as e:
            logger.error(f"Failed to sync workflow export for {workflow_id}: {e}")
            raise
    
    def subscribe_to_updates(self, update_type: str, callback: callable):
        """Subscribe to specific update types"""
        if update_type not in self.update_subscribers:
            self.update_subscribers[update_type] = []
        
        self.update_subscribers[update_type].append(callback)
        logger.info(f"New subscriber added for update type: {update_type}")
    
    def unsubscribe_from_updates(self, update_type: str, callback: callable):
        """Unsubscribe from specific update types"""
        if update_type in self.update_subscribers:
            try:
                self.update_subscribers[update_type].remove(callback)
                logger.info(f"Subscriber removed from update type: {update_type}")
            except ValueError:
                logger.warning(f"Callback not found for update type: {update_type}")
    
    async def notify_subscribers(self, update_type: str, update: dict):
        """Notify all subscribers of an update"""
        subscribers = self.update_subscribers.get(update_type, [])
        
        if not subscribers:
            return
        
        logger.debug(f"Notifying {len(subscribers)} subscribers for update type: {update_type}")
        
        for callback in subscribers:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(update)
                else:
                    callback(update)
            except Exception as e:
                logger.error(f"Subscriber notification failed: {e}")
    
    def get_active_updates(self) -> Dict[str, dict]:
        """Get currently active updates"""
        return self.active_updates.copy()
    
    def get_update_stats(self) -> dict:
        """Get update processing statistics"""
        total_updates = len(self.active_updates)
        completed = len([u for u in self.active_updates.values() if u.get("status") == "completed"])
        failed = len([u for u in self.active_updates.values() if u.get("status") == "failed"])
        processing = len([u for u in self.active_updates.values() if u.get("status") == "processing"])
        
        return {
            "total_updates": total_updates,
            "completed": completed,
            "failed": failed,
            "processing": processing,
            "queue_size": self.update_queue.qsize(),
            "subscriber_count": sum(len(subs) for subs in self.update_subscribers.values()),
            "is_running": self.is_running
        }
    
    def clear_completed_updates(self, older_than_minutes: int = 60):
        """Clear completed updates older than specified minutes"""
        cutoff_time = datetime.now().timestamp() - (older_than_minutes * 60)
        
        to_remove = []
        for update_id, update_data in self.active_updates.items():
            if update_data.get("status") in ["completed", "failed"]:
                completed_at = update_data.get("completed_at") or update_data.get("failed_at")
                if completed_at:
                    try:
                        update_time = datetime.fromisoformat(completed_at).timestamp()
                        if update_time < cutoff_time:
                            to_remove.append(update_id)
                    except ValueError:
                        # If we can't parse the timestamp, remove it anyway
                        to_remove.append(update_id)
        
        for update_id in to_remove:
            del self.active_updates[update_id]
        
        if to_remove:
            logger.info(f"Cleared {len(to_remove)} completed updates older than {older_than_minutes} minutes")

# Global live updater instance
live_updater = LiveUpdater()

