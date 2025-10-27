"""
Hot Modification Services
Enables real-time updates to running agents without stopping them.
"""

from .agent_modifier import HotAgentModifier
from .live_updater import LiveUpdater, live_updater

__all__ = ["HotAgentModifier", "LiveUpdater", "live_updater"]
