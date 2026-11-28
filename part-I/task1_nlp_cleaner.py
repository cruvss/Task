import os
import json 
import re
import Stemmer
import copy

from _stopwords import ENGLISH_STOP_WORDS


INPUT_PATH = "data/support_tickets.json"
OUTPUT_PATH = "data/cleaned_tickets.json"



def clean_tickets(tickets: list[dict]) -> list[dict]:

    raw_tickets = copy.deepcopy(tickets)
    
    cleaned_tickets = []
    seen = set()

    for ticket in raw_tickets:
        # Remove duplicates
        ticket_id = ticket["ticket_id"]
        if ticket_id in seen:
            continue
        seen.add(ticket_id)
        
        # Remove invalid queries
        if ticket["query"] is None or not ticket["query"].strip():
            continue

        # Clean query text
        ticket["query"] = re.sub(r"<[^>]+>", "", ticket["query"]).strip() 
        if not ticket["query"]:
            continue


        cleaned_tickets.append(ticket)

    return cleaned_tickets


def preprocess_text(text: str) -> list[str]:
    stemmer = Stemmer.Stemmer("english")

    #lowercase
    text = text.lower()

    # Remove punctuation and special characters
    text = "".join(char for char in text if char.isalnum() or char.isspace() )

    # Tokenize text
    tokens = text.split()

    # Remove stopwords
    filtered_tokens = [word for word in tokens if word not in ENGLISH_STOP_WORDS]

    # Apply stemming 
    stemmed_tokens = stemmer.stemWords(filtered_tokens)

    return stemmed_tokens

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
    
    records_to_save = copy.deepcopy(cleaned_tickets)

    for ticket in records_to_save:
        ticket["query"] = " ".join(ticket["query"])
        
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(records_to_save, f, indent=4)
        
    print(f"Cleaned tickets saved to {OUTPUT_PATH}")
    

# main program flow 
with open(INPUT_PATH, "r", encoding="utf-8") as f:
    raw_data = json.load(f)

# clean tickets
cleaned_tickets = clean_tickets(raw_data)

# preprocess queries
for ticket in cleaned_tickets:
    ticket["query"] = preprocess_text(ticket["query"])

# Analyze processed tickets
analyze_tickets(cleaned_tickets)

# Save processed tickets
save(cleaned_tickets)





