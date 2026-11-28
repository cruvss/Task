import os
import json 
import re
import Stemmer
import copy
from collections import Counter 

from _stopwords import ENGLISH_STOP_WORDS


INPUT_PATH = "data/support_tickets.json"
OUTPUT_PATH = "data/cleaned_tickets.json"


with open(INPUT_PATH, "r", encoding="utf-8") as f:
    raw_data = json.load(f)

def clean_tickets(tickets: list[dict]) -> list[dict]:

    raw_tickets = copy.deepcopy(tickets)
    
    cleaned_tickets = []
    seen = set()

    for ticket in raw_tickets:
        # Remove invalid queries
        if ticket["query"] is None or not ticket["query"].strip():
            continue

        # Clean query text
        ticket["query"] = re.sub(r"<[^>]+>", "", ticket["query"]).strip() 
        if not ticket["query"]:
            continue

        # Remove duplicates
        ticket_id = ticket["ticket_id"]
        if ticket_id in seen:
            continue

        seen.add(ticket_id)
        cleaned_tickets.append(ticket)

    return cleaned_tickets


def preprocess_tickets(tickets: list[dict], save: bool = False) -> list[dict]:

    processed_tickets = copy.deepcopy(tickets)
    stemmer = Stemmer.Stemmer("english")

    for ticket in processed_tickets:

        # Convert text to lowercase
        query = ticket["query"].lower()

        # Remove special characters and punctuation
        alphanumeric_text = "".join(char for char in query if char.isalnum() or char == " ")

        # Tokenize text
        tokens = alphanumeric_text.split()

        # Remove stopwords
        filtered_tokens = [word for word in tokens if word not in ENGLISH_STOP_WORDS]

        # Apply stemming
        stemmed_tokens = stemmer.stemWords(filtered_tokens)

        # Store processed text
        if save:
            ticket["query"] = " ".join(stemmed_tokens)
        else:
            ticket["query"] = stemmed_tokens

    return processed_tickets


def analyze_tickets(cleaned_tickets: list[dict]):
    
    tickets = copy.deepcopy(cleaned_tickets)
    
    valid_by_cat = {}
    freq_keywords = {}
    
    for ticket in tickets:
        query = ticket["query"]
        valid_by_cat[ticket["category"]] = valid_by_cat.get(ticket["category"], 0) + 1
        
        for word in query:
            freq_keywords[word] = freq_keywords.get(word,0)+1
    
    top_5 = sorted(freq_keywords.items(), key= lambda x:x[1], reverse=True)[:5]
    
    print(f"Number of valid tickets per category: {valid_by_cat}")
    print(f"Top 5 most frequent keyword across all cleaned queries: {top_5}")


def save(cleaned_tickets: list[dict]):
    os.makedirs("data", exist_ok=True)
        
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(cleaned_tickets, f, indent=4)
    

analyze_tickets(preprocess_tickets(clean_tickets(raw_data)))
clean_data = preprocess_tickets(clean_tickets(raw_data), save=True)
save(clean_data)



