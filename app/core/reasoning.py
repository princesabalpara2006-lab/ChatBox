from app.utils.logger import get_logger

logger = get_logger(__name__)


class ReActEngine:

    @staticmethod
    def run(query: str) -> dict:
        """
        Executes a simulated ReAct (Reasoning and Action) loop to plan and analyze the query.
        Logs the reasoning steps (Thought -> Action -> Observation).
        """
        logger.info("Executing ReAct reasoning engine...")

        thought = f"Understanding user query: {query}"
        logger.info(f"ReAct Thought: {thought}")

        # Check for unsafe keywords or intent
        if "hack" in query.lower():
            action = "Checking safety rules"
            logger.info(f"ReAct Action: {action}")

            observation = "Unsafe request detected"
            logger.info(f"ReAct Observation: {observation}")

            final_answer = "Request rejected due to safety policy."
            logger.info(f"ReAct Final Answer: {final_answer}")

            return {
                "thought": thought,
                "action": action,
                "observation": observation,
                "final_answer": final_answer
            }

        action = "Generating safe response"
        logger.info(f"ReAct Action: {action}")

        observation = "Query appears safe"
        logger.info(f"ReAct Observation: {observation}")

        final_answer = "Safe response generated."
        logger.info(f"ReAct Final Answer: {final_answer}")

        return {
            "thought": thought,
            "action": action,
            "observation": observation,
            "final_answer": final_answer
        }
