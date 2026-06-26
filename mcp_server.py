from pydantic import Field
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base

mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

@mcp.tool(
    name="read_doc_contents",
    description="Read the contents of a document and returns it as a string"
)
def read_documents(
    doc_id: str = Field(description="Id of the document to read")
):
    if doc_id not in docs:
        return ValueError(f"Doc with id {doc_id} not found")

    return docs[doc_id]

@mcp.tool(
    name="edit_document",
    description="Edit the contents of an existing document"
)
def edit_document(
    doc_id: str = Field(description="Id of the document to edit"),
    old_content: str = Field(description="The exact string to find and replace in the document"),
    new_content: str = Field(description="The string to replace old_content with"),
):
    if doc_id not in docs:
        return ValueError(f"Doc with id {doc_id} not found")

    if old_content not in docs[doc_id]:
        return ValueError(f"old_content not found in document '{doc_id}'")

    docs[doc_id] = docs[doc_id].replace(old_content, new_content)
    return f"Document '{doc_id}' updated successfully"

@mcp.resource(
    "docs://documents",
    mime_type="application/json"
)
def list_docs() -> list[str]:
    return list(docs.keys())

@mcp.resource(
    "docs://documents/{doc_id}",
    mime_type="text/plain"
)
def fetch_doc(doc_id: str) -> str:
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    return docs[doc_id]
    
@mcp.prompt(
    name="format",
    description="Rewrites the contents of the document in Markdown format."
)
def format_document(
    doc_id: str = Field(description="Id of the document to format")
) -> list[base.Message]:
    prompt = f"""
Your goal is to reformat a document to be written with markdown syntax.

The id of the document you need to reformat is:
<document_id>
{doc_id}
</document_id>

Add in headers, bullet points, tables, etc as necessary. Feel free to add in structure.
Use the 'edit_document' tool to edit the document. After the document has been reformatted...
"""

    return [
        base.UserMessage(prompt)
    ]


@mcp.prompt(
    name="summarize",
    description="Summarizes the contents of a document."
)
def summarize_document(
    doc_id: str = Field(description="Id of the document to summarize")
) -> list[base.Message]:
    prompt = f"""
Your goal is to summarize the contents of a document in a clear and concise way.

The id of the document you need to summarize is:
<document_id>
{doc_id}
</document_id>

Use the 'read_doc_contents' tool to read the document, then provide a brief summary covering the main points.
"""

    return [
        base.UserMessage(prompt)
    ]


if __name__ == "__main__":
    mcp.run(transport="stdio")
