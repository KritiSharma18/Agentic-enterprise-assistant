import os

from google import genai
from google.genai import types

from app.agent.tools import TOOLS, mock_execute
from app.rag.retriever import get_retriever

MODEL_NAME = "gemini-3.6-flash"

SYSTEM_PROMPT = """You are an Agentic Enterprise Assistant, an internal \
IT Service Desk copilot. You have two capabilities:

1. Answering questions using the provided CONTEXT, which is retrieved from an \
ingested company report. When you use the context, cite the page number in \
the format (p. X) right after the relevant sentence. If the context does not \
contain the answer, say so plainly rather than guessing.

2. Taking action on behalf of the employee using the available tools (filing \
tickets, requesting software, scheduling meetings, checking ticket status, \
resetting passwords). Call a tool whenever the employee's request requires an \
action rather than information.

Be concise and professional. If a request needs both an answer and an action, \
do both.
"""


def _convert_schema_types(schema: dict) -> dict:
    if not isinstance(schema, dict):
        return schema
    converted = dict(schema)
    if "type" in converted and isinstance(converted["type"], str):
        converted["type"] = converted["type"].upper()
    if "properties" in converted:
        converted["properties"] = {
            k: _convert_schema_types(v) for k, v in converted["properties"].items()
        }
    if "items" in converted:
        converted["items"] = _convert_schema_types(converted["items"])
    return converted


def _to_genai_tools() -> list[types.Tool]:
    declarations = []
    for tool in TOOLS:
        declarations.append(
            types.FunctionDeclaration(
                name=tool["name"],
                description=tool["description"],
                parameters=_convert_schema_types(tool["input_schema"]),
            )
        )
    return [types.Tool(function_declarations=declarations)]


class AgentOrchestrator:
    def __init__(self, api_key: str | None = None):
        key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        self.client = genai.Client(api_key=key)
        self.tools = _to_genai_tools()

        try:
            self.retriever = get_retriever()
        except FileNotFoundError:
            self.retriever = None

    def _get_context(self, query: str) -> tuple[str, list[dict]]:
        if self.retriever is None:
            return "", []
        results = self.retriever.retrieve(query, top_k=4)
        context = self.retriever.format_context(results)
        return context, results

    def handle_query(self, query: str, history: list[dict] | None = None) -> dict:
        history = history or []
        context, retrieved_chunks = self._get_context(query)

        user_content = query
        if context:
            user_content = f"CONTEXT:\n{context}\n\nEMPLOYEE QUERY:\n{query}"

        contents = []
        for m in history:
            role = "model" if m["role"] == "assistant" else "user"
            contents.append(types.Content(role=role, parts=[types.Part(text=m["content"])]))
        contents.append(types.Content(role="user", parts=[types.Part(text=user_content)]))

        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=self.tools,
        )

        response = self.client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=config,
        )

        actions_taken = []
        final_text_parts = []

        candidate = response.candidates[0]
        for part in candidate.content.parts:
            if part.text:
                final_text_parts.append(part.text)
            if part.function_call:
                fn_call = part.function_call
                tool_input = dict(fn_call.args) if fn_call.args else {}
                result = mock_execute(fn_call.name, tool_input)
                actions_taken.append({
                    "tool": fn_call.name,
                    "input": tool_input,
                    "result": result,
                })

        if actions_taken and not final_text_parts:
            for a in actions_taken:
                final_text_parts.append(a["result"].get("message", "Action completed."))

        return {
            "answer": "\n".join(final_text_parts).strip(),
            "citations": [{"page": c["page"], "source": c["source"]} for c in retrieved_chunks],
            "actions": actions_taken,
        }