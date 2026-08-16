## 2025-02-23 - Cross-user Credential Leakage in Streamlit
**Vulnerability:** User-provided OpenAI API keys in the Streamlit frontend sidebar were being written directly to `os.environ["OPENAI_API_KEY"]`.
**Learning:** In a deployed Streamlit application, `os.environ` modifies the global state of the entire Python process, meaning one user's API key is leaked to and used by all other concurrent user sessions on that instance.
**Prevention:** Always store user-specific sensitive data in `st.session_state` rather than global variables or environment dictionaries, and pass credentials securely via parameters or HTTP headers to backend services.
