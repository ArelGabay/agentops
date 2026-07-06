import time

from agentops import (
    AgentOpsAPIError,
    AgentOpsClient,
    AgentOpsRequestError,
    SpanTracker,
    TraceTracker,
)


def retrieve_order(question: str) -> str:
    return "Order #A1001 status: delivered"


def generate_answer(question: str, order_context: str) -> str:
    return "Your order has been delivered."


def evaluate_answer(answer: str) -> dict[str, object]:
    if "delivered" in answer.lower():
        return {
            "score": 95,
            "result": "pass",
            "hallucination_score": 3,
            "feedback": "Demo answer matched the expected delivery status.",
        }

    return {
        "score": 60,
        "result": "fail",
        "hallucination_score": 40,
        "feedback": "Demo answer did not match the expected delivery status.",
    }


def main() -> None:
    client = AgentOpsClient()

    try:
        question = "Where is my order?"

        with TraceTracker(
            client=client,
            agent_id="agent-demo-1",
            input_text=question,
            provider="openai",
            raw_status="completed",
        ) as trace:
            trace_id = trace.id
            if trace_id is None:
                raise RuntimeError("Trace id was not created.")

            print(f"Created trace: {trace_id}")

            with SpanTracker(
                client,
                trace_id=trace_id,
                name="Retrieve Order",
                span_type="tool",
                input_text=question,
            ) as span:
                time.sleep(0.01)
                order_context = retrieve_order(question)
                span.set_output(order_context)

            print(f"Created span: {span.id}")

            with SpanTracker(
                client,
                trace_id=trace_id,
                name="Generate Answer",
                span_type="llm",
                input_text=order_context,
                provider="openai",
                raw_status="completed",
            ) as span:
                time.sleep(0.01)
                answer = generate_answer(question, order_context)
                span.set_output(answer)

            print(f"Created span: {span.id}")

            with SpanTracker(
                client,
                trace_id=trace_id,
                name="Format Final Answer",
                span_type="workflow",
                input_text=answer,
            ) as span:
                time.sleep(0.01)
                final_answer = answer.strip()
                span.set_output(final_answer)

            print(f"Created span: {span.id}")

            trace.set_output(final_answer)

        evaluation = evaluate_answer(final_answer)
        created_evaluation = client.create_evaluation(
            trace_id=trace_id,
            evaluator_name="Demo Rule Evaluator",
            **evaluation,
        )

        print(f"Created evaluation: {created_evaluation['id']}")
    except (AgentOpsAPIError, AgentOpsRequestError) as error:
        print(f"AgentOps SDK error: {error}")
        raise

if __name__ == "__main__":
    main()
