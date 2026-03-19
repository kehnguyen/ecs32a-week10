Task: API Connection
Prompt: How do I connect Streamlit to Hugging Face API and display a response?
Suggestion: Gave an example using requests.post() with headers and a payload containing a test message. It also suggested using st.secrets to securely store the API token.
Modificatioin & Reflection: an example using requests.post() with headers and a payload containing a test message. It also suggested using st.secrets to securely store the API token.

Task 2: Debugging JSON
Prompt: Why am i getting a JSONDecodeError when reading memory.json
Suggestion: AI explained that the error occurs when the JSON file is empty or improperly formatted, and suggested initializing it with an empty JSON object like {}.
Modifications & Reflections: I updated my memory.json file to include {}. After this change, the error was resolved and my program was able to read and write data correctly.

Task 3: Multi-turn conversation
Prompt: How can I build a multi-turn chat interface in Streamlit that remembers previous messages and sends conversation history to the API?
Suggestion: recommended using st.chat_message() to display messages and st.chat_input() for user input. It also suggested storing conversation history in st.session_state and appending both user and assistant messages after each interaction. It explained how to send the full message history to the API so the model maintains context.
My Modifications & Reflections: I implemented the session state logic to store chat history and adjusted the message formatting to match the API’s expected structure. The chat interface worked correctly, and the model was able to maintain context across multiple messages. I also ensured the input bar stayed fixed at the bottom and the conversation scrolled properly.

Task 4: Chat Management
Prompt: How do I implement multiple chat sessions in Streamlit with a sidebar that allows switching, creating, and deleting chats?
Suggestion: suggested using st.sidebar to create a navigation panel with a “New Chat” button, a list of chats stored in session state, and logic to switch between chats. It also recommended assigning each chat a unique ID, title, and timestamp, and adding a delete button for each chat entry.
Modifications & Reflections: I adapted the sidebar UI to include visual highlighting for the active chat and implemented switching logic without overwriting existing conversations. I also ensured that deleting a chat removed it from the session state and updated the active chat if necessary. 

Task 5: Chat Persistence
Prompt: How can I save each chat session to a JSON file and reload them when the Streamlit app starts?
Suggestion: explained how to create a chats/ directory and save each chat as a separate JSON file containing a chat ID, title, timestamp, and message history. It also described how to load all JSON files at startup and populate the sidebar with existing chats. 
Modifications & Reflections: I implemented file saving and loading using Python’s json module and ensured each chat had a unique filename based on its ID. I also added logic to reload chats on startup and maintain consistency between session state and stored files. After testing, chats persisted correctly between sessions, and deletions properly removed files from disk.

Task 6: User Memory
Prompt: How can I extract user preferences from messages and store them in a JSON file to personalize future chatbot responses?
Suggestion: suggested making a second API call after each assistant response to extract user traits (such as name, preferences, or interests) and store them in a memory.json file. It also recommended injecting the stored memory into the system prompt for future API calls and displaying the saved traits in the Streamlit sidebar.
Modifications & Reflections: I used the idea of a second API call but had to tweak the prompt so the model consistently returned clean JSON that I could parse without errors. I also adjusted how the memory was updated so new information would merge with existing data instead of overwriting it. After adding a sidebar section to display the stored traits and testing with different inputs, I confirmed that the app was actually remembering details like user preferences and using them to make responses more personalized.