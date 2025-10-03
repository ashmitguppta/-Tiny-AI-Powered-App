import streamlit as st
import os
import time
from groq import Groq
from pypdf import PdfReader
from io import BytesIO
import requests
from bs4 import BeautifulSoup

# --- 1. Configuration and Initialization ---

# Check for Groq API Key
try:
    groq_api_key = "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"
except KeyError:
    st.error("GROQ_API_KEY not found in Streamlit Secrets. Please configure .streamlit/secrets.toml.")
    st.stop()

# Initialize the Groq client
client = Groq(api_key=groq_api_key)

# Set up the Streamlit page
st.set_page_config(page_title="Groq AI App", layout="wide")

# Completion Headline
st.header("✅ AI App: Q&A Bot & Text Summarizer (Tasks 1 & 2 Complete)")
st.caption("A high-speed AI application powered by Groq's LPU.")

# --- 2. Data Processing Functions ---

def get_pdf_text(pdf_doc):
    """Extracts text from an uploaded PDF file."""
    text = ""
    reader = PdfReader(pdf_doc)
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

def get_url_text(url):
    """Scrapes and extracts text from a given URL."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status() 
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script_or_style in soup(['script', 'style']):
            script_or_style.decompose()

        # Get text and clean it up
        text = ' '.join(soup.stripped_strings)
        return text
    except requests.exceptions.RequestException as e:
        st.error(f"Error accessing URL: {e}")
        return None
    except Exception as e:
        st.error(f"Error processing web content: {e}")
        return None

# --- 3. Sidebar and State Management ---

# Define available models and their IDs
MODEL_OPTIONS = {
    "Llama 3.1 8B (Fastest)": "llama-3.1-8b-instant",
    "Llama 3.3 70B (Powerful)": "llama-3.3-70b-versatile",
}

if "knowledge_base" not in st.session_state:
    st.session_state.knowledge_base = ""
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Hello! I'm ready to answer general questions or summarize your files/links."}]

with st.sidebar:
    st.header("Configuration & Data Source")
    
    # Model Selection
    selected_model_name = st.selectbox(
        "Choose a Groq Model",
        options=list(MODEL_OPTIONS.keys()),
        index=0
    )
    GROQ_MODEL = MODEL_OPTIONS[selected_model_name]
    st.info(f"Using Model: **{GROQ_MODEL}**")

    # Temperature Slider
    temperature = st.slider(
        "Temperature (Creativity/Randomness)",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.05
    )

    st.subheader("Document / Web Summarizer")
    
    # File Uploader (Task 2 & RAG)
    uploaded_file = st.file_uploader("Upload a PDF or TXT file", type=["pdf", "txt"])
    url_input = st.text_input("Or paste a website URL to summarize:")
    
    # Clear knowledge base button
    if st.session_state.knowledge_base:
         if st.button("Clear Knowledge Base"):
            st.session_state.knowledge_base = ""
            st.success("Knowledge Base cleared. Back to general chat.")
            st.rerun()

    if uploaded_file or url_input:
        process_button = st.button("Process Data for Summarization")
        if process_button:
            with st.spinner("Processing file/URL..."):
                file_content = None
                
                if uploaded_file:
                    if uploaded_file.name.endswith('.pdf'):
                        file_content = get_pdf_text(uploaded_file)
                    else: # Assuming .txt or other text format
                        string_data = uploaded_file.read().decode("utf-8")
                        file_content = string_data
                
                elif url_input:
                    file_content = get_url_text(url_input)

                if file_content:
                    st.session_state.knowledge_base = file_content[:30000] # Cap size for API
                    st.success(f"Data Loaded: {len(file_content)} characters processed.")
                
                # Automatically trigger summarization
                if st.session_state.knowledge_base:
                     st.session_state.summarize_trigger = True


    st.subheader("Chat Tools")
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.session_state.messages.append({"role": "assistant", "content": "Chat history cleared. How can I help you now?"})
        st.rerun()

# --- 4. Core API Interaction Function ---

def get_groq_response(messages, model, temp):
    """Fetches the streaming response from the Groq API."""
    try:
        messages_api = [{"role": m["role"], "content": m["content"]} for m in messages]

        stream = client.chat.completions.create(
            model=model,
            messages=messages_api,
            temperature=temp,
            stream=True,
        )
        return stream
    except Exception as e:
        st.error(f"An error occurred with the Groq API: {e}")
        return None

# --- 5. Main Chat Logic ---

# Display existing chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- Summarization Trigger (Task 2 Logic) ---
if "summarize_trigger" in st.session_state and st.session_state.summarize_trigger:
    st.session_state.summarize_trigger = False # Reset the trigger
    
    if st.session_state.knowledge_base:
        # Create a special prompt for summarization
        summary_prompt = (
            "Summarize the following text in 3 concise and informative sentences. "
            "Do not add any preamble, only provide the 3 sentences. "
            f"TEXT TO SUMMARIZE: \n\n{st.session_state.knowledge_base}"
        )
        st.session_state.messages.append({"role": "user", "content": "Please summarize the document."})
        st.chat_message("user").markdown("Please summarize the uploaded document/URL.")
        
        # Manually invoke the summary prompt
        with st.chat_message("assistant"):
            start_time = time.process_time()
            
            # The summary is treated as a single, fresh turn
            summary_messages = [{"role": "system", "content": summary_prompt}] 
            
            groq_stream = get_groq_response(summary_messages, GROQ_MODEL, temperature=0.2) # Lower temp for summarization
            
            if groq_stream:
                full_response = ""
                response_placeholder = st.empty()
                for chunk in groq_stream:
                    if chunk.choices and chunk.choices[0].delta.content:
                        full_response += chunk.choices[0].delta.content
                        response_placeholder.markdown(full_response + "▌")
                
                end_time = time.process_time()
                latency = end_time - start_time
                
                final_markdown = f"**Document Summary (Task 2):**\n\n{full_response}\n\n---\n*Response generated by {GROQ_MODEL} in **{latency:.2f} seconds**.*"
                response_placeholder.markdown(final_markdown)
                
                # Add the summary to chat history for context continuity if needed
                st.session_state.messages.append({"role": "assistant", "content": f"Summary: {full_response}"})


# --- Q&A Bot Logic (Task 1) ---
if prompt := st.chat_input("Ask your question here..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)

    # Contextual RAG check
    system_prompt = "You are a helpful and extremely fast AI assistant."
    if st.session_state.knowledge_base:
        # Override system prompt to use the loaded document as context for RAG
        system_prompt = (
            "You are a helpful and extremely fast Q&A bot. "
            "Answer the user's question based ONLY on the following context. "
            "If the answer is not in the context, politely state that the information is not available in the provided document."
            f"\n\nCONTEXT:\n\n{st.session_state.knowledge_base}"
        )
        
    # Build messages list, including the RAG context if available
    messages_for_api = [{"role": "system", "content": system_prompt}] + [
        {"role": m["role"], "content": m["content"]} for m in st.session_state.messages if m["role"] != "system"
    ]


    # Display assistant response
    with st.chat_message("assistant"):
        start_time = time.process_time() # Start timing

        # Get streaming response from Groq
        groq_stream = get_groq_response(messages_for_api, GROQ_MODEL, temperature)

        if groq_stream:
            full_response = ""
            # Create a placeholder for the streamed response
            response_placeholder = st.empty()
            
            # Stream the response chunk by chunk
            for chunk in groq_stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    full_response += chunk.choices[0].delta.content
                    response_placeholder.markdown(full_response + "▌") # Show typing cursor
            
            # Finalize the response and display latency
            end_time = time.process_time() # Stop timing
            latency = end_time - start_time
            
            # Combine response with latency footnote
            final_markdown = f"{full_response}\n\n---\n*Response generated by {GROQ_MODEL} in **{latency:.2f} seconds**.*"
            response_placeholder.markdown(final_markdown)

            # Add final assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": full_response})