"""Research Manager: turns the bull/bear debate into a structured investment plan for the trader."""

from __future__ import annotations

from tradingagents.agents.schemas import ResearchPlan, render_research_plan
from tradingagents.agents.utils.agent_utils import (
    get_instrument_context_from_state,
    get_language_instruction,
)
from tradingagents.agents.utils.structured import (
    bind_structured,
    invoke_structured_or_freetext,
)


def create_research_manager(llm):
    structured_llm = bind_structured(llm, ResearchPlan, "Research Manager")

    def research_manager_node(state) -> dict:
        instrument_context = get_instrument_context_from_state(state)
        history = state["investment_debate_state"].get("history", "")

        investment_debate_state = state["investment_debate_state"]

        prompt = f"""As the Research Manager, critically evaluate the debate and deliver a clear, actionable investment plan.

{instrument_context}

---

**Your Task:**
1. **Consolidate** the debate into unique, non-redundant arguments from each side
2. **Weigh** the strongest bull vs bear points
3. **Decide** on a clear rating with rationale

**Rating Scale** (use exactly one):
- **Buy**: Strong conviction in bull thesis; take or grow position
- **Overweight**: Constructive view; gradually increase exposure
- **Hold**: Balanced view; maintain current position
- **Underweight**: Cautious view; trim exposure
- **Sell**: Strong conviction in bear thesis; exit or avoid

Commit to a clear stance; reserve Hold only when evidence is genuinely balanced.

**In your rationale, include a consolidated summary:**
- Key Bull Points (deduplicated bullets)
- Key Bear Points (deduplicated bullets)
- Why one side's arguments are more compelling

---

**Debate History:**
{history}""" + get_language_instruction()

        investment_plan = invoke_structured_or_freetext(
            structured_llm,
            llm,
            prompt,
            render_research_plan,
            "Research Manager",
        )

        new_investment_debate_state = {
            "judge_decision": investment_plan,
            "history": investment_debate_state.get("history", ""),
            "bear_history": investment_debate_state.get("bear_history", ""),
            "bull_history": investment_debate_state.get("bull_history", ""),
            "current_response": investment_plan,
            "count": investment_debate_state["count"],
        }

        return {
            "investment_debate_state": new_investment_debate_state,
            "investment_plan": investment_plan,
        }

    return research_manager_node
