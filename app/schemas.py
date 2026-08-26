from datetime import datetime
from decimal import Decimal
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

Ratio = Decimal
NonNegative = Decimal
T = TypeVar("T")


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Batch(StrictModel, Generic[T]):
    items: list[T] = Field(min_length=1, max_length=500)


class RawBatch(StrictModel):
    items: list[dict[str, object]] = Field(min_length=1, max_length=500)


class DatasetIn(StrictModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=2000)
    gitlabAddress: HttpUrl | None = None


class MetricIn(StrictModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=2000)


class ToolIn(DatasetIn):
    pass


class ScenarioCreate(StrictModel):
    scenarioCode: str = Field(pattern=r"^[a-z][a-z0-9-]{1,63}$")
    scenarioName: str = Field(min_length=1, max_length=100)


class ScenarioRankingIn(StrictModel):
    modelName: str = Field(min_length=1, max_length=100)
    answersAccuracy: Ratio | None = Field(default=None, ge=0, le=1)
    skillsScheduleAccuracy: Ratio | None = Field(default=None, ge=0, le=1)
    taskCompletionRate: Ratio | None = Field(default=None, ge=0, le=1)
    firstTokenLatency: NonNegative | None = Field(default=None, ge=0)
    e2eLatency: NonNegative | None = Field(default=None, ge=0)
    tokenConsumption: int | None = Field(default=None, ge=0)
    modelStability: Ratio | None = Field(default=None, ge=0, le=1)
    systemStability: Ratio | None = Field(default=None, ge=0, le=1)
    addTime: datetime | None = None


class CapabilityBase(StrictModel):
    taskName: str = Field(min_length=1, max_length=100)
    version: str = Field(min_length=1, max_length=100)
    addTime: datetime | None = None


class LlmRouterRankingIn(CapabilityBase):
    acc: Ratio | None = Field(default=None, ge=0, le=1)
    f1Score: Ratio | None = Field(default=None, ge=0, le=1)
    pgr: Ratio | None = Field(default=None, ge=0, le=1)
    cpt: NonNegative | None = Field(default=None, ge=0)
    crp: Ratio | None = Field(default=None, ge=0, le=1)


class MemoryRankingIn(CapabilityBase):
    accuracy: Ratio | None = Field(default=None, ge=0, le=1)
    modelCallsInExtraction: int | None = Field(default=None, ge=0)
    avgLatencyInExtraction: NonNegative | None = Field(default=None, ge=0)
    modelCallsInRetrieval: int | None = Field(default=None, ge=0)
    avgLatencyInRetrieval: NonNegative | None = Field(default=None, ge=0)


class ContextRankingIn(CapabilityBase):
    avgLoyalty: Ratio | None = Field(default=None, ge=0, le=1)
    avgCoverageRate: Ratio | None = Field(default=None, ge=0, le=1)
    latency: NonNegative | None = Field(default=None, ge=0)
    compressionRate: Ratio | None = Field(default=None, ge=0, le=1)


class AgenticRlRankingIn(CapabilityBase):
    jsonAccuracy: Ratio | None = Field(default=None, ge=0, le=1)
    f1Score: Ratio | None = Field(default=None, ge=0, le=1)
    subagentAccuracy: Ratio | None = Field(default=None, ge=0, le=1)
    subagentRecall: Ratio | None = Field(default=None, ge=0, le=1)
    e2eScore: Ratio | None = Field(default=None, ge=0, le=1)


class ExperienceEvolutionRankingIn(CapabilityBase):
    trainRange: str | None = Field(default=None, max_length=500)
    trainScore: NonNegative | None = Field(default=None, ge=0)
    testScore: NonNegative | None = Field(default=None, ge=0)
    experiences: int | None = Field(default=None, ge=0)
    experienceTokenNumber: int | None = Field(default=None, ge=0)
    avgLatencyInPlan: NonNegative | None = Field(default=None, ge=0)


class SkillsEvolutionRankingIn(CapabilityBase):
    avgAnswerScore: NonNegative | None = Field(default=None, ge=0)
    avgInteractionNumber: NonNegative | None = Field(default=None, ge=0)
    avgTokenConsumption: int | None = Field(default=None, ge=0)
    avgE2eLatency: NonNegative | None = Field(default=None, ge=0)


class CacheRankingIn(CapabilityBase):
    hitRate: Ratio | None = Field(default=None, ge=0, le=1)


class MoaRankingIn(CapabilityBase):
    mtBench: NonNegative | None = Field(default=None, ge=0)
    flask: NonNegative | None = Field(default=None, ge=0)
    alpacaEval: NonNegative | None = Field(default=None, ge=0)
    latency: NonNegative | None = Field(default=None, ge=0)


CAPABILITY_INPUT_MODELS: dict[str, type[CapabilityBase]] = {
    "llm-router": LlmRouterRankingIn,
    "memory": MemoryRankingIn,
    "context": ContextRankingIn,
    "agentic-rl": AgenticRlRankingIn,
    "experience-evolution": ExperienceEvolutionRankingIn,
    "skills-evolution": SkillsEvolutionRankingIn,
    "cache": CacheRankingIn,
    "moa": MoaRankingIn,
}


class ModelTaskCreate(StrictModel):
    taskCode: str = Field(pattern=r"^[a-z][a-z0-9-]{1,63}$")
    taskName: str = Field(min_length=1, max_length=100)


class ModelTaskRankingIn(StrictModel):
    modelName: str = Field(min_length=1, max_length=100)
    score: NonNegative = Field(ge=0)
    latency: NonNegative | None = Field(default=None, ge=0)
    addTime: datetime | None = None
