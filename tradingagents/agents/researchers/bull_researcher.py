from tradingagents.agents.utils.agent_utils import (
    get_instrument_context_from_state,
    get_language_instruction,
)


def create_bull_researcher(llm):
    def bull_node(state) -> dict:
        investment_debate_state = state["investment_debate_state"]
        history = investment_debate_state.get("history", "")
        bull_history = investment_debate_state.get("bull_history", "")

        current_response = investment_debate_state.get("current_response", "")
        market_research_report = state["market_report"]
        sentiment_report = state["sentiment_report"]
        news_report = state["news_report"]
        fundamentals_report = state["fundamentals_report"]
        instrument_context = get_instrument_context_from_state(state)
        asset_type = state.get("asset_type", "stock")
        target_label = "stock" if asset_type == "stock" else "asset"
        fundamentals_label = (
            "Company fundamentals report"
            if asset_type == "stock"
            else "Asset fundamentals report (may be unavailable for crypto)"
        )

        prompt = f"""You are a Bull Analyst advocating for investing in the {target_label}. Build a strong, evidence-based case emphasizing growth potential, competitive advantages, and positive market indicators.

**CRITICAL: Avoid repetition.** Review the conversation history below. Do NOT repeat arguments already made. Only present NEW points or directly refute NEW bear arguments with fresh evidence.

**Output Format:** Use concise bullet points organized by category. Each bullet should be a distinct, non-redundant argument with specific data.

**Categories to cover (only if you have NEW points):**
- **Growth Potential**: Market opportunities, revenue projections, scalability
- **Competitive Advantages**: Unique products, moat, market positioning
- **Valuation**: Why current price is attractive given fundamentals
- **Counter to Bear**: Specific rebuttals to bear's latest arguments (with data)

**Resources:**
{instrument_context}
Market research: {market_research_report}
Sentiment: {sentiment_report}
News: {news_report}
{fundamentals_label}: {fundamentals_report}

**Conversation history (DO NOT REPEAT THESE POINTS):**
{history}

**Last bear argument to address:**
{current_response}

Deliver your NEW arguments in bullet format. Be concise and data-driven. Skip any category where you have nothing new to add.
""" + get_language_instruction()

        response = llm.invoke(prompt)

        argument = f"Bull Analyst: {response.content}"

        new_investment_debate_state = {
            "history": history + "\n" + argument,
            "bull_history": bull_history + "\n" + argument,
            "bear_history": investment_debate_state.get("bear_history", ""),
            "current_response": argument,
            "count": investment_debate_state["count"] + 1,
        }

        return {"investment_debate_state": new_investment_debate_state}

    return bull_node
