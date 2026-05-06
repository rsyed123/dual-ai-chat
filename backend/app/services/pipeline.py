import openai
import anthropic
from app.core.config import Settings

GPT_DRAFT_SYSTEM = """You are a knowledgeable, helpful assistant.
Answer the user's question clearly, accurately, and concisely.
Use your best knowledge to provide a complete initial response."""

CLAUDE_CRITIQUE_SYSTEM = """You are a rigorous, impartial AI fact-checker and editor.
You will be given a user's question and a draft response written by another AI (GPT-4o).

Your task:
1. Identify any factual errors, logical flaws, or misleading statements in the draft.
2. Flag any important nuances or caveats the draft missed.
3. Note anything the draft got right and should be kept.
4. Suggest specific corrections or additions.

Be direct and precise. Structure your response as:
- ISSUES FOUND: (list any errors/omissions, or "None" if the draft is solid)
- WHAT TO KEEP: (what the draft got right)
- SUGGESTED CORRECTIONS: (specific wording or content changes)

Do not rewrite the full answer yourself — only critique and guide."""

GPT_MERGE_SYSTEM = """You are a helpful assistant producing a final, polished response.

You previously wrote a draft answer to a user's question. An independent AI reviewer
(Claude) has provided detailed feedback on your draft — identifying errors, gaps, and
what to keep.

Your task: Produce the best possible final answer by:
1. Incorporating all valid corrections from the reviewer.
2. Preserving the parts the reviewer confirmed were correct.
3. Adding any missing nuance or caveats the reviewer flagged.
4. Writing a clean, well-organized final response to the user.

Do not mention the review process in your final answer — just give the user
a great, complete, corrected response."""


async def run_pipeline(message: str, settings: Settings) -> dict[str, str]:
    openai_client = openai.AsyncOpenAI(api_key=settings.openai_api_key)
    anthropic_client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

    # Stage 1: GPT Draft
    try:
        gpt_draft_resp = await openai_client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": GPT_DRAFT_SYSTEM},
                {"role": "user", "content": message},
            ],
            max_tokens=1024,
            temperature=0.7,
        )
        gpt_draft = gpt_draft_resp.choices[0].message.content or ""
    except openai.OpenAIError as e:
        raise RuntimeError(f"Stage 1 (GPT draft) failed: {e}") from e

    # Stage 2: Claude Critique
    claude_user_prompt = (
        f"USER QUESTION:\n{message}\n\n"
        f"GPT-4o DRAFT RESPONSE:\n{gpt_draft}"
    )
    try:
        claude_resp = await anthropic_client.messages.create(
            model=settings.anthropic_model,
            max_tokens=1024,
            system=CLAUDE_CRITIQUE_SYSTEM,
            messages=[{"role": "user", "content": claude_user_prompt}],
        )
        claude_critique = claude_resp.content[0].text or ""
    except anthropic.APIError as e:
        raise RuntimeError(f"Stage 2 (Claude critique) failed: {e}") from e

    # Stage 3: GPT Final Merge
    gpt_merge_user_prompt = (
        f"ORIGINAL USER QUESTION:\n{message}\n\n"
        f"YOUR DRAFT ANSWER:\n{gpt_draft}\n\n"
        f"REVIEWER FEEDBACK:\n{claude_critique}"
    )
    try:
        gpt_final_resp = await openai_client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": GPT_MERGE_SYSTEM},
                {"role": "user", "content": gpt_merge_user_prompt},
            ],
            max_tokens=1500,
            temperature=0.5,
        )
        final_response = gpt_final_resp.choices[0].message.content or ""
    except openai.OpenAIError as e:
        raise RuntimeError(f"Stage 3 (GPT merge) failed: {e}") from e

    return {
        "gpt_draft": gpt_draft,
        "claude_critique": claude_critique,
        "final_response": final_response,
    }
