from typing import NotRequired, TypedDict

# These payload types describe the data shape the SDK sends to the backend.


class TracePayload(TypedDict):
    agent_id: str
    status: str
    started_at: str
    input_text: NotRequired[str]
    output_text: NotRequired[str]
    latency_ms: NotRequired[int]
    total_tokens: NotRequired[int]
    total_cost: NotRequired[float]
    ended_at: NotRequired[str]


class SpanPayload(TypedDict):
    trace_id: str
    name: str
    span_type: str
    status: str
    started_at: str
    input_text: NotRequired[str]
    output_text: NotRequired[str]
    latency_ms: NotRequired[int]
    ended_at: NotRequired[str]
    total_tokens: NotRequired[int]
    total_cost: NotRequired[float]


class EvaluationPayload(TypedDict):
    trace_id: str
    evaluator_name: str
    score: float
    result: str
    hallucination_score: NotRequired[float]
    feedback: NotRequired[str]
