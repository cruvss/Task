import requests
import logging

logging.basicConfig(level=logging.INFO,
                   format="%(asctime)s - %(levelname)s - %(message)s",
                   datefmt="%Y-%m-%d %H:%M:%S")

url = "https://jsonplaceholder.typicode.com/posts"

def get_posts():
    try:
        logging.info("Starting API request: %s", url)
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        first_five_post = data[:5]

        clean_posts = []

        for post in first_five_post:
            clean_post = {
                "doc_id": post["id"],
                "title": post["title"].strip(),
                "content": post["body"].replace("\n", " ").strip(),
                "word_count": len(post["body"].split())
            }

            clean_posts.append(clean_post)
        
        logging.info("Sucessfully fetched and cleaned %d posts", len(clean_posts))
        return clean_posts
        
    except requests.exceptions.Timeout:
        logging.error("Request timed out.")

    except requests.exceptions.ConnectionError:
        logging.error("Connection failed. Connect to the internet")

    except requests.exceptions.HTTPError as e:
        logging.error("HTTP error occured: %s", e)
        
    except requests.exceptions.RequestException as e:
        logging.error("Request failed: %s", e)

    logging.warning("Using fallback mock documents.")
    fallback_posts = [
        {
            "doc_id": 999,
            "title": "Mock document one",
            "content": "This is a fallback document for testing.",
            "word_count": 8
        },
        {
            "doc_id": 1000,
            "title": "Mock document two",
            "content": "This is another fallback document.",
            "word_count": 6
        }
    ]
    
    return fallback_posts
    
clean_posts = get_posts()

