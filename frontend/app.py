import os
import time

import requests
import streamlit as st

API_BASE = os.environ.get("API_BASE", "http://127.0.0.1:8000/api/v1").rstrip("/")
st.set_page_config(page_title="ContextFlow RAG — TechMart", layout="wide")
st.sidebar.title("TechMart learning application")
token = st.sidebar.text_input("Your local API token", type="password")
if st.session_state.get("previous_token") != token:
    for key in ("conversation_id", "last_answer"):
        st.session_state.pop(key, None)
    st.session_state.previous_token = token


def api(method: str, path: str, **kwargs):
    try:
        response = requests.request(
            method,
            API_BASE + path,
            headers={"Authorization": f"Bearer {token}"},
            timeout=(10, 180),
            allow_redirects=False,
            **kwargs,
        )
        if not 200 <= response.status_code < 300:
            try:
                error = response.json()["error"]
                st.error(f"{error['message']} (request {error['request_id']})")
            except (ValueError, KeyError):
                st.error(f"API request failed with HTTP {response.status_code}")
            st.stop()
        return response.json()
    except requests.RequestException:
        st.error("Cannot reach the API. Check port 8000 and the server learning log.")
        st.stop()


if not token:
    st.info("Open your ignored .local-tokens.json locally and paste your own role token here.")
    st.stop()
identity = api("GET", "/me")
role = identity["role"]
manager = role in {"knowledge_manager", "admin"}
st.sidebar.caption(f"Signed in locally as {identity['user_id']} ({role})")
screen = st.sidebar.radio(
    "Screen",
    [
        "Dashboard",
        "Assistant",
        "Documents",
        "Search playground",
        "Evaluation centre",
        "Administration",
    ],
)
kbs = api("GET", "/knowledge-bases")["results"]
kb_ids = [kb["id"] for kb in kbs]
if not kb_ids:
    st.warning("No knowledge bases are assigned to this role.")
    st.stop()
kb = st.sidebar.selectbox("Knowledge base", kb_ids)

if screen == "Dashboard":
    st.title("Dashboard")
    counts = api("GET", "/dashboard")
    for name in ("documents", "chunks", "knowledge_bases", "my_retrieval_requests"):
        st.metric(name.replace("_", " ").title(), counts[name])
    st.json(api("GET", "/health"))
    page = api("GET", "/documents", params={"limit": 20, "offset": 0})
    st.caption("First 20 visible documents: inspect status and version in Documents.")
    st.dataframe(page["results"])

elif screen == "Assistant":
    st.title("TechMart assistant")
    if st.button("Start a new conversation"):
        st.session_state.pop("conversation_id", None)
        st.session_state.pop("last_answer", None)
    if st.session_state.get("conversation_id"):
        history = api("GET", f"/conversations/{st.session_state.conversation_id}/messages")
        for turn in history["results"]:
            with st.chat_message("user"):
                st.write(turn["question"])
            with st.chat_message("assistant"):
                st.write(turn["answer"])
    st.caption("For precise price/RAM comparisons, enable typed catalogue filters.")
    use_products = st.checkbox("Include filtered catalogue records")
    category = st.selectbox("Product category", ["laptops", "phones"])
    price = st.number_input("Price strictly below (GBP)", min_value=0, value=1000)
    ram = st.number_input("Minimum RAM (GB)", min_value=0, value=16)
    question = st.chat_input("Ask about TechMart policies or the filtered products", max_chars=2000)
    if question:
        payload = {
            "question": question,
            "knowledge_base_id": kb,
            "top_k": 5,
            "conversation_id": st.session_state.get("conversation_id"),
        }
        if use_products:
            payload["product_filters"] = {
                "category": category,
                "max_price": str(price),
                "min_ram": ram,
            }
        with st.spinner("Retrieving evidence and preparing an answer…"):
            result = api("POST", "/chat", json=payload)
        st.session_state.conversation_id = result["conversation_id"]
        st.session_state.last_answer = result
        st.rerun()
    if st.session_state.get("last_answer"):
        result = st.session_state.last_answer
        st.caption(f"Result: {result['status']}")
        for citation in result["citations"]:
            with st.expander(f"{citation['chunk_id']} — {citation['title']}"):
                st.write(citation["passage"])
                st.caption(
                    f"Page: {citation.get('page_number')}; section: {citation.get('section')}"
                )
        rating = st.selectbox(
            "Feedback",
            ["helpful", "incorrect", "missing_information", "incorrect_citation", "irrelevant"],
        )
        if st.button("Save feedback"):
            api("POST", "/feedback", json={"message_id": result["message_id"], "rating": rating})
            st.success("Feedback saved")

elif screen == "Documents":
    st.title("Knowledge bases and documents")
    page_number = st.number_input("Page (20 documents each)", min_value=1, value=1)
    docs = api("GET", "/documents", params={"limit": 20, "offset": (page_number - 1) * 20})[
        "results"
    ]
    st.dataframe(docs)
    if docs:
        selected = st.selectbox("Inspect document", [doc["id"] for doc in docs])
        doc = api("GET", "/documents/" + selected)
        st.json(doc)
        if manager:
            title = st.text_input("Document title", doc["title"])
            if st.button("Save title"):
                api("PATCH", "/documents/" + selected, json={"title": title})
                st.success("Title saved")
            confirm = st.checkbox(
                "I confirm deletion of the selected document and its searchable content"
            )
            if st.button("Delete selected document", disabled=not confirm):
                result = api("DELETE", "/documents/" + selected)
                st.json(result)
    if manager:
        st.subheader("Upload a new document or replace an existing one")
        replacement = st.text_input(
            "Existing document ID for replacement (leave empty for a new document)"
        )
        upload = st.file_uploader(
            "PDF, TXT, MD, CSV or JSON", type=["pdf", "txt", "md", "csv", "json"]
        )
        if upload and st.button("Ingest file"):
            with st.spinner("Parsing, embedding and activating the document…"):
                metadata = {"knowledge_base_id": kb}
                if replacement.strip():
                    metadata["document_id"] = replacement.strip()
                result = api(
                    "POST",
                    "/documents/upload",
                    data=metadata,
                    files={"file": (upload.name, upload.getvalue(), upload.type)},
                )
            st.json(result)
            if result.get("job_id"):
                st.json(api("GET", "/ingestion/jobs/" + result["job_id"]))
        st.subheader("Create a knowledge base")
        new_id = st.text_input("New knowledge base ID", placeholder="techmart-manuals")
        name = st.text_input("Name")
        if st.button("Create knowledge base"):
            st.json(api("POST", "/knowledge-bases", json={"id": new_id, "name": name}))

elif screen == "Search playground":
    st.title("Search playground")
    query = st.text_input("Question or terms", "how long can I send an item back?")
    top_k = st.slider("Results per method", 1, 20, 5)
    if st.button("Compare document retrieval"):
        for method in ("keyword", "full-text", "vector", "hybrid"):
            started = time.perf_counter()
            data = api(
                "POST",
                "/search/" + method,
                json={"query": query, "top_k": top_k, "knowledge_base_id": kb},
            )
            st.subheader(f"{method}: {(time.perf_counter() - started) * 1000:.0f} ms")
            st.dataframe(data["results"])
    st.subheader("Exact product retrieval")
    category = st.selectbox("Category", ["laptops", "phones"])
    price = st.number_input("Maximum exclusive price", min_value=0, value=1000)
    ram = st.number_input("Minimum RAM", min_value=0, value=16)
    if st.button("Run relational query"):
        st.dataframe(
            api(
                "GET",
                "/products",
                params={"category": category, "max_price": price, "min_ram": ram},
            )["results"]
        )

elif screen == "Evaluation centre":
    st.title("Evaluation centre")
    if not manager:
        st.info("A knowledge manager runs evaluations using the fixed synthetic test set.")
    else:
        st.caption(
            "Default: retrieval only. Human claim-support scores remain unscored until reviewed."
        )
        paid = st.checkbox("Also generate answers (makes paid Bedrock calls)")
        if st.button("Run fixed evaluation"):
            with st.spinner("Evaluating…"):
                result = api("POST", "/evaluations", json={"generate_answers": paid, "top_k": 5})
            st.json(result)
        run_id = st.text_input("Existing evaluation run ID")
        if st.button("Load run"):
            st.json(api("GET", "/evaluations/" + run_id))

elif screen == "Administration":
    st.title("Administration and settings")
    if role not in {"admin", "auditor"}:
        st.info("An administrator or auditor can inspect this screen.")
    else:
        st.subheader("Effective configuration")
        st.json(api("GET", "/settings"))
        st.caption(
            "Edit validated server configuration in .env, then restart the API. "
            "Changing an embedding revision also requires re-ingestion."
        )
        st.subheader("Recent audit events")
        st.dataframe(api("GET", "/audit")["results"])
        if role == "admin":
            users = api("GET", "/admin/users")["results"]
            st.dataframe(users)
            other = st.selectbox(
                "User to edit", [u["id"] for u in users if u["id"] != identity["user_id"]]
            )
            new_role = st.selectbox(
                "Role",
                ["customer", "employee", "knowledge_manager", "admin", "auditor", "agent_service"],
            )
            active = st.checkbox("Active", value=True)
            if st.button("Save user access"):
                st.json(
                    api("PATCH", "/admin/users/" + other, json={"role": new_role, "active": active})
                )
            st.subheader("Knowledge base permission")
            grant_role = st.selectbox(
                "Grant role",
                ["customer", "employee", "knowledge_manager", "admin", "auditor", "agent_service"],
            )
            read = st.checkbox("May read")
            write = st.checkbox("May write")
            if st.button("Save permission"):
                st.json(
                    api(
                        "PUT",
                        f"/knowledge-bases/{kb}/permissions/{grant_role}",
                        json={"can_read": read, "can_write": write},
                    )
                )
