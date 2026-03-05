"""Base agent class with MAF AgentBase patterns and OpenTelemetry tracing."""

import logging
from abc import ABC, abstractmethod
from typing import Any

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from opentelemetry import trace

from app.config import settings

tracer = trace.get_tracer("impressions-generator.agents")
logger = logging.getLogger(__name__)

# Shared Foundry SDK 2.x project client (lazy-initialised)
_foundry_client: AIProjectClient | None = None


def get_foundry_client() -> AIProjectClient:
    """Return a shared AIProjectClient for Azure AI Foundry SDK 2.x."""
    global _foundry_client
    if _foundry_client is None:
        if settings.FOUNDRY_PROJECT_CONNECTION_STRING:
            _foundry_client = AIProjectClient.from_connection_string(
                credential=DefaultAzureCredential(),
                conn_str=settings.FOUNDRY_PROJECT_CONNECTION_STRING,
            )
        else:
            _foundry_client = AIProjectClient(
                credential=DefaultAzureCredential(),
                endpoint=settings.OPENAI_ENDPOINT,
            )
        logger.info("Foundry AIProjectClient initialised")
    return _foundry_client


class AgentResult:
    """Standardised result from any agent in the pipeline."""

    def __init__(
        self,
        success: bool,
        data: dict[str, Any] | None = None,
        error: str | None = None,
        confidence: float = 1.0,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        self.success = success
        self.data = data or {}
        self.error = error
        self.confidence = confidence
        self.metadata = metadata or {}

    def to_dict(self) -> dict[str, Any]:
        return {
            "success": self.success,
            "data": self.data,
            "error": self.error,
            "confidence": self.confidence,
            "metadata": self.metadata,
        }


class BaseAgent(ABC):
    """
    Base class for all agents — follows MAF AgentBase patterns.

    Each agent receives a shared Foundry SDK 2.x AIProjectClient via
    ``get_foundry_client()`` and participates in the orchestrated pipeline
    managed by the Supervisor.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        self.logger = logging.getLogger(f"agent.{name}")

    @property
    def foundry_client(self) -> AIProjectClient:
        """Convenience accessor for the shared Foundry client."""
        return get_foundry_client()

    @abstractmethod
    async def execute(self, context: dict[str, Any]) -> AgentResult:
        """Execute the agent's task given a pipeline context."""
        ...

    async def run(self, context: dict[str, Any]) -> AgentResult:
        """Run the agent with OpenTelemetry tracing (MAF lifecycle hook)."""
        with tracer.start_as_current_span(
            f"agent.{self.name}",
            attributes={"agent.name": self.name, "agent.framework": "MAF"},
        ) as span:
            self.logger.info("Agent '%s' starting", self.name)
            try:
                result = await self.execute(context)
                span.set_attribute("agent.success", result.success)
                span.set_attribute("agent.confidence", result.confidence)
                if result.error:
                    span.set_attribute("agent.error", result.error)
                self.logger.info(
                    "Agent '%s' completed (success=%s, confidence=%.2f)",
                    self.name,
                    result.success,
                    result.confidence,
                )
                return result
            except Exception as e:
                span.set_attribute("agent.success", False)
                span.set_attribute("agent.error", str(e))
                span.record_exception(e)
                self.logger.exception("Agent '%s' failed", self.name)
                return AgentResult(success=False, error=str(e), confidence=0.0)
