from bs4 import BeautifulSoup
import requests
import json
import time 


pagenum= 1 #this is the number that is appened at ?page= it should incriment by 1 each time until there are no more pages to scrape
baseurl = "https://www.hobbylobby.com/yarn-needle-art/yarn-tools/yarn/c/5-126-1001"# bas url
data = [] # this is where all the data will be stored in a list of dicts

while True:
    url = f"{baseurl}?page={pagenum}"
    print(f"Scraping page {pagenum}... URL: {url}") #error handling to see if url is correct
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.7727.137 Mobile Safari/537.36 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"}
        
        access = requests.get(url, headers=headers, timeout=10) # this is the request to the url with a user agent and timeout
        access.raise_for_status() # this will raise an error if the status code is not 200
        doc = BeautifulSoup(access.text, "html.parser") # this is the parsing of the html
        tag = doc.find_all("script", id="__NEXT_DATA__") # this is finding the script tag with the id of __NEXT_DATA__ which contains all the data we need
 
        
        page_data = json.loads(tag[0].string) # this is loading the json data from the script tag
        data.append(page_data) # this is appending the data to the list
        print(f"Page {pagenum} scraped successfully.")
        
        pagenum += 1 # this is incrementing the page number for the next loop
        time.sleep(1) # this is a delay to avoid overwhelming the server
        
        if not page_data: # this is checking if there are no more pages to scrape
            print("there are no more pages to scrape.")
            break
        

    except requests.exceptions.RequestException as e:
        print(f"Error accessing {url}: {e}")
        break
    
    if data:
        with open("hobbylobby_data.json", "w") as f:
            json.dump(data, f, indent=4)
        print("Data saved to hobbylobby_data.json")



# pagenum = 1
# baseurl = "https://www.hobbylobby.com/yarn-needle-art/yarn-tools/yarn/c/5-126-1001"
# while True:
#     url = f"{baseurl}?page={pagenum}"
#     result = requests.get(url)
#     doc = BeautifulSoup(result.text, "html.parser")
#     tag = doc.find_all("script", id="__NEXT_DATA__")
#     if not tag:
#         print("No more pages to scrape.")
#         break

# with open("something.json", "w") as f:
#     json.dump(json.loads(tag[0].string), f, indent=4)

# print(tag)
# for tag in doc(["script", "style", "svg", "noscript"]):
#     tag.decompose()
# print(result.text) this prints all html ugly style use this to see if url works


#///FIND ALL TAGS AND THERE CLASS\\\\
#tags = doc.find_all("a")
    #print(tags)
#// FIND FIRST TAG AND CLASS \\\\
    #tag = doc.title
    #print(tag)
#///find just the class name of the tag\\\\
    #tag = doc.title
    #print(tag.string)
# NOTE: if you add tag.string ="hello" when you run print(doc) that tag will then be named hello this is usefull for tracking down what you actually need

#// NAVIGATING WITHIN TAGS (FINDING CHILDREN) \\\\
    #tags = doc.find_all("p")[0]
    #print(tags.find_all("a"))  this will find all the a tags within the first p tag