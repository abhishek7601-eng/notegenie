"""AI agent: Gemini decides which tool to use."""
import ast
import operator

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Mod: operator.mod, ast.Pow: operator.pow,
    ast.USub: operator.neg,
}

PROMPT = """You are NoteGenie, a friendly study assistant.
- For questions about the user's notes, ALWAYS call search_notes first and answer only from it.
- Cite the file name and page. If the notes do not contain the answer, say so.
- Use calculator for arithmetic.
- For a quiz or summary, search the notes first, then write it.
- Reply in the user's language (English, Hindi or Hinglish)."""


def safe_eval(expression: str) -> float:
    def walk(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            left, right = walk(node.left), walk(node.right)
            if isinstance(node.op, ast.Pow) and (abs(right) > 100 or abs(left) > 1e6):
                raise ValueError("number too large")
            return OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](walk(node.operand))
        raise ValueError("only basic arithmetic is allowed")

    return walk(ast.parse(expression, mode="eval").body)


def make_agent(db, api_key: str, model: str, used_sources: set):
    @tool
    def search_notes(query: str) -> str:
        """Search the uploaded study notes."""
        results = []
        for d in db.similarity_search(query, k=4):
            ref = f"{d.metadata['source']} (page {d.metadata['page']})"
            used_sources.add(ref)
            results.append(f"[{ref}]\n{d.page_content}")
        return "\n\n".join(results)

    @tool
    def calculator(expression: str) -> str:
        """Evaluate arithmetic such as (45+55)/2."""
        try:
            return str(safe_eval(expression))
        except Exception as e:
            return f"Error: {e}"

    llm = ChatGoogleGenerativeAI(model=model, google_api_key=api_key)
    return create_agent(llm, tools=[search_notes, calculator], system_prompt=PROMPT)
