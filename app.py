import streamlit as st
import pandas as pd
import time
import requests
import os
from langchain_community.llms import Ollama
from langchain.chains import RetrievalQA
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.document_loaders import TextLoader
from langchain.text_splitter import CharacterTextSplitter

# Function to get Ollama host URL
def get_ollama_host():
    # Try environment variable first, then fallback to localhost
    ollama_host = os.getenv('OLLAMA_HOST', 'localhost:11434')
    if not ollama_host.startswith('http'):
        ollama_host = f"http://{ollama_host}"
    return ollama_host

# Function to check if Ollama is running
def check_ollama_connection():
    ollama_url = get_ollama_host()
    try:
        response = requests.get(f"{ollama_url}/api/tags", timeout=5)
        return response.status_code == 200
    except requests.RequestException:
        # Try alternative hosts if primary fails
        try:
            response = requests.get("http://host.docker.internal:11434/api/tags", timeout=5)
            return response.status_code == 200
        except requests.RequestException:
            return False

# Function to wait for Ollama to be ready
def wait_for_ollama():
    with st.spinner("Waiting for Ollama service to start..."):
        max_retries = 30
        for i in range(max_retries):
            if check_ollama_connection():
                st.success("Ollama service is ready!")
                return True
            time.sleep(2)
        st.error("Failed to connect to Ollama service")
        return False

# Load datasets
@st.cache_data
def load_data():
    faculty_df = pd.read_csv("data/faculty_workload.csv")
    timetable_df = pd.read_csv("data/timetable.csv")
    return faculty_df, timetable_df

# Load and process documents
@st.cache_resource
def setup_vectorstore():
    try:
        # Load policies text
        loader = TextLoader("data/policies.txt")
        docs = loader.load()
        
        # Load CSV data and convert to text documents
        faculty_df = pd.read_csv("data/faculty_workload.csv")
        timetable_df = pd.read_csv("data/timetable.csv")
        
        # Convert faculty data to text format for embedding
        faculty_texts = []
        for _, row in faculty_df.iterrows():
            faculty_text = f"""
            Faculty: {row['Name']}
            Faculty ID: {row['FacultyID']}
            Department: {row['Department']}
            Course: {row['Course']}
            Hours Per Week: {row['HoursPerWeek']}
            Total Workload: {row['TotalWorkload']}
            Lab Hours: {row['LabHours']}
            Tutorial Hours: {row['TutorialHours']}
            """
            faculty_texts.append(faculty_text)
        
        # Convert timetable data to text format for embedding
        timetable_texts = []
        for _, row in timetable_df.iterrows():
            timetable_text = f"""
            Schedule Entry:
            Day: {row['Day']}
            Time: {row['Time']}
            Course: {row['Course']}
            Faculty: {row['Faculty']}
            Room: {row['Room']}
            Department: {row['Department']}
            Year: {row['Year']}
            Semester: {row['Semester']}
            Student Count: {row['StudentCount']}
            """
            timetable_texts.append(timetable_text)
        
        # Combine all texts
        all_texts = docs[0].page_content + "\n\n" + "\n".join(faculty_texts) + "\n\n" + "\n".join(timetable_texts)
        
        # Split documents into chunks
        text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        texts = text_splitter.split_text(all_texts)
        
        # Create documents from texts
        from langchain.schema import Document
        documents = [Document(page_content=text) for text in texts]
        
        # Create vector store with HuggingFace embeddings
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        vectordb = Chroma.from_documents(documents, embeddings, persist_directory="./chroma_db")
        vectordb.persist()
        return vectordb
    except Exception as e:
        st.error(f"Error setting up vector store: {str(e)}")
        # Fallback: create a simple text-based system
        return None

# Function to reset ChromaDB
def reset_vectorstore():
    try:
        import shutil
        # Remove existing ChromaDB directory
        if os.path.exists("./chroma_db"):
            shutil.rmtree("./chroma_db")
        
        # Clear cache to force recreation
        st.cache_resource.clear()
        
        # Recreate vectorstore
        return setup_vectorstore()
    except Exception as e:
        st.error(f"Error resetting vector store: {str(e)}")
        return None

# Initialize LLM
@st.cache_resource
def setup_llm():
    if not check_ollama_connection():
        if not wait_for_ollama():
            return None
    
    # List of models to try in order of preference (memory efficient first)
    models_to_try = ["gemma2:2b", "tinyllama", "llama3.2:3b", "llama3:8b", "phi3:mini", "mistral:7b"]
    
    ollama_url = get_ollama_host()
    
    for model_name in models_to_try:
        try:
            llm = Ollama(model=model_name, base_url=ollama_url)
            # Test the connection with a simple prompt
            test_response = llm.invoke("Hello")
            if test_response:
                st.success(f"✅ Using {model_name} model for AI responses (Host: {ollama_url})")
                return llm
        except Exception as e:
            st.warning(f"⚠️ Failed to load {model_name}: {str(e)}")
            # Try alternative host if primary fails
            try:
                llm = Ollama(model=model_name, base_url="http://host.docker.internal:11434")
                test_response = llm.invoke("Hello")
                if test_response:
                    st.success(f"✅ Using {model_name} model for AI responses (Host: host.docker.internal:11434)")
                    return llm
            except Exception as e2:
                continue
    
    st.error("❌ Failed to initialize any AI model")
    return None

faculty_df, timetable_df = load_data()
vectordb = setup_vectorstore()
llm = setup_llm()

if llm and vectordb:
    # Create RAG chain
    qa = RetrievalQA.from_chain_type(llm=llm, retriever=vectordb.as_retriever())
else:
    qa = None

# Streamlit UI
st.title("🎓 Faculty Timetable & Workload Assistant")

# Display system status
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Faculty Records", len(faculty_df))
with col2:
    st.metric("Timetable Entries", len(timetable_df))
with col3:
    if st.button("🔄 Reset AI Database"):
        with st.spinner("Resetting ChromaDB..."):
            vectordb = reset_vectorstore()
            if vectordb:
                # Update qa chain
                qa = RetrievalQA.from_chain_type(llm=llm, retriever=vectordb.as_retriever()) if llm else None
                st.success("✅ Database reset successful!")
                st.rerun()
            else:
                st.error("❌ Failed to reset database")

# Display current data
with st.expander("📊 Current Faculty Workload"):
    st.dataframe(faculty_df)

with st.expander("📅 Current Timetable"):
    st.dataframe(timetable_df)

st.markdown("---")

if qa:
    st.subheader("🤖 AI Assistant")
    query = st.text_input("Ask a question (e.g., 'What are Dr. Venkat Rao's time slots?', 'Who is free on Tuesday at 2 PM?'):")
    
    if query:
        with st.spinner("Processing your query..."):
            try:
                # Enhanced context with more specific data
                enhanced_query = f"""
                Based on the following data, please answer the question: {query}
                
                FACULTY DATA SUMMARY:
                Total Faculty: {len(faculty_df)}
                Departments: {', '.join(faculty_df['Department'].unique())}
                
                FACULTY DETAILS:
                {faculty_df.to_string(index=False)}
                
                TIMETABLE DATA:
                {timetable_df.to_string(index=False)}
                
                Please provide a specific answer based on this data. If asking about schedules, refer to the timetable data.
                If asking about workload, refer to the faculty workload data.

                If Anyother Question is asked and that's too with our timetable, Try to Calculate the answer. 
                """
                
                answer = qa.run(enhanced_query)
                st.write("**Answer:**", answer)
                
                # Show relevant data if query mentions specific faculty
                query_lower = query.lower()
                for name in faculty_df['Name']:
                    if name.lower() in query_lower:
                        st.write("**📊 Relevant Faculty Info:**")
                        faculty_info = faculty_df[faculty_df['Name'] == name]
                        st.dataframe(faculty_info)
                        
                        st.write("**📅 Schedule:**")
                        schedule_info = timetable_df[timetable_df['Faculty'] == name]
                        if not schedule_info.empty:
                            st.dataframe(schedule_info)
                        else:
                            st.write("No scheduled classes found in timetable.")
                        break
                        
            except Exception as e:
                st.error(f"Error processing query: {str(e)}")
                # Enhanced fallback search
                st.info("🔍 Searching through data directly...")
                
                query_lower = query.lower()
                
                # Faculty-specific queries
                for name in faculty_df['Name']:
                    if name.lower() in query_lower:
                        st.write(f"**Found information for {name}:**")
                        faculty_info = faculty_df[faculty_df['Name'] == name]
                        st.dataframe(faculty_info)
                        
                        schedule_info = timetable_df[timetable_df['Faculty'] == name]
                        if not schedule_info.empty:
                            st.write("**Schedule:**")
                            st.dataframe(schedule_info)
                        else:
                            st.write("No scheduled classes found in timetable.")
                        break
                else:
                    # Day-based queries
                    for day in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']:
                        if day in query_lower:
                            day_cap = day.capitalize()
                            day_schedule = timetable_df[timetable_df['Day'] == day_cap]
                            if not day_schedule.empty:
                                st.write(f"**{day_cap} Schedule:**")
                                st.dataframe(day_schedule)
                                
                                if 'free' in query_lower:
                                    busy_faculty = set(day_schedule['Faculty'])
                                    all_faculty = set(faculty_df['Name'])
                                    free_faculty = all_faculty - busy_faculty
                                    if free_faculty:
                                        st.write(f"**Faculty potentially free on {day_cap}:** {', '.join(free_faculty)}")
                            break
else:
    st.warning("⚠️ AI features are not available. Running in basic mode.")
    st.info("You can still view and search through the data using the basic features below.")
    
    # Enhanced basic functionality without AI
    st.subheader("📊 Faculty and Timetable Data")
    
    tab1, tab2, tab3 = st.tabs(["Faculty Search", "Timetable Search", "Quick Queries"])
    
    with tab1:
        st.write("**Faculty Information:**")
        # Search functionality
        search_faculty = st.text_input("Search faculty by name or department:")
        if search_faculty:
            filtered_faculty = faculty_df[
                faculty_df['Name'].str.contains(search_faculty, case=False, na=False) |
                faculty_df['Department'].str.contains(search_faculty, case=False, na=False) |
                faculty_df['Course'].str.contains(search_faculty, case=False, na=False)
            ]
            st.write(filtered_faculty)
        else:
            st.write(faculty_df)
    
    with tab2:
        st.write("**Timetable Information:**")
        # Day filter
        selected_day = st.selectbox("Filter by day:", ["All"] + list(timetable_df['Day'].unique()))
        if selected_day != "All":
            filtered_timetable = timetable_df[timetable_df['Day'] == selected_day]
        else:
            filtered_timetable = timetable_df
        st.write(filtered_timetable)
    
    with tab3:
        st.write("**Quick Information:**")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("Show Faculty Workload Summary"):
                summary = faculty_df.groupby('Department')['HoursPerWeek'].sum().reset_index()
                st.write("**Workload by Department:**")
                st.write(summary)
        
        with col2:
            if st.button("Show Weekly Schedule Overview"):
                schedule_summary = timetable_df['Day'].value_counts()
                st.write("**Classes per Day:**")
                st.write(schedule_summary)
        
        # Simple search functionality
        st.write("**Simple Query Answering:**")
        query = st.text_input("Ask a simple question (e.g., 'Who teaches AI', 'Tuesday schedule'):")
        if query:
            query_lower = query.lower()
            if any(word in query_lower for word in ['free', 'available']):
                if 'tuesday' in query_lower:
                    tuesday_faculty = set(timetable_df[timetable_df['Day'] == 'Tuesday']['Faculty'])
                    all_faculty = set(faculty_df['Name'])
                    free_faculty = all_faculty - tuesday_faculty
                    st.write(f"**Faculty potentially free on Tuesday:** {', '.join(free_faculty) if free_faculty else 'None found'}")
            elif 'teaches' in query_lower or 'teach' in query_lower:
                for course in faculty_df['Course'].unique():
                    if course.lower() in query_lower:
                        teacher = faculty_df[faculty_df['Course'] == course]['Name'].iloc[0]
                        st.write(f"**{course} is taught by:** {teacher}")
            elif any(day in query_lower for day in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday']):
                day_name = next((day for day in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'] 
                               if day.lower() in query_lower), None)
                if day_name:
                    day_schedule = timetable_df[timetable_df['Day'] == day_name]
                    if not day_schedule.empty:
                        st.write(f"**{day_name} Schedule:**")
                        st.write(day_schedule)
                    else:
                        st.write(f"No classes found for {day_name}")
            else:
                st.write("Try queries like: 'Who teaches AI?', 'Tuesday schedule', 'Who is free on Tuesday?'")
