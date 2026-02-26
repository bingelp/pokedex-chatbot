# Pokedex Chatbot

## Project Overview
We are building a chatbot that answers questions about Pokemon based off details from the Pokedex (`pokedex.json`). The chatbot will utilize a RAG to process users questions and then provide context to an LLM which will return human readable responses. In the chance an LLM is not avaliable, a deterministic fallback will be provided. Users will be able to ask a wide variety of questions which will aid them in learning more about specific pokemon as well as effectivness in battle based off the pokemon's typings. Some example questions would be:
 - "What types is Charizard weak to?"
 - "What is Gengar's HP?
 - "List the fairy pokemon"
 - "What types are effective against fire type?"
 
## Pokedex Schema:
The `pokedex.schema.json` describes the schema for the `pokedex.json`. See the `description` properties for explanations of what the property represents.

## Tech Stack: 
- RAG: Python, ChromaDB, langchain, OpenAI
- API: FastApi
- UI: Next.js, React, Tailwind, Typescript


## Implementation:
- For the RAG portion of this app use Python. Create a virtual environment as needed. It will need to injest `pokedex.json`, create appropriate embeddings and then add them to the vector database. For this project we will use ChromaDB. When chunking, ensure that record perserving is used. The `id` is guranteed to be unique, however questions will often contain the pokemon's `name`. Use OpenAI for the LLM. An API key will need to be provided via an env variable. If it not set, utilize the determinisitic fallback. The LLM should only use the context provided and should not use other outside resources. 
- There will need to be an API for the UI to call. It will need at least one endpoint that will take the question from the user and return the generated response.
- The user interface will look like a typical chatbot. It will appear as a popover in the bottom-right of a larger page (blank in this case). There will be an input and submit button for users to input their question and a box containing the messages from the conversation (chatbot responses left aligned, user input right aligned). The style should be modern. 
- Generate a README.md indicating the details of the application and how to run it. If needed, provide a script to run and/or a vscode specific config file. 


## Core Features:
The chatbot should be able to handle various types of questions.

### Information about the individal pokemon such as:
- What are the stats for Bulbasaur?
- What is the atk stat for Squirtle?
- What type is Bulbauar?
- What habitat is Suicune from?
- Tell me about Charizard
- List the fire type pokemon
- How many grass type pokemon are there?
- What does metapod evolve from?
- What does metapod evolve to?

### Information about battles 
- What types are effective against water types?
- What types can be used to attack Charizard?
- What types can be used to defend against Charizard?


## Additional Considerations:
While the RAG can by implemented in a single python file, it would be beneficial to break the code into multiple files for extensibility purposes. For example, if additional metadta needs to be added to a specific pokemon (such as moves), it would be nice to have a way to update the existing vector database with the additional meta data without having to reingest everything. Should also be able to add new questions based off the new metadata. 

## Constraints:
- The RAG and LLM should not use resources outside of the data provided in `pokedex.json` and the schema `pokedex.schema.json`. 
- 