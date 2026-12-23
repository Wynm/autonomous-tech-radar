import sys
import json
import urllib.request
import urllib.error

def fetch_hn_ai_sentiment():
    """
    أداة أتمتة خفيفة لتحليل مشاعر المطورين تجاه الذكاء الاصطناعي 
    من خلال جلب أحدث قصص Hacker News والبحث عن الكلمات المفتاحية المتعلقة بنماذج AI.
    """
    ai_keywords = ['openai', 'anthropic', 'claude', 'gpt', 'llama', 'gemini', 'mistral', 'deepseek']
    positive_words = ['great', ' amazing', 'love', 'best', 'faster', 'impressive', 'good']
    negative_words = ['bad', 'awful', 'slow', 'fail', 'issue', 'problem', 'worse']
    
    top_stories_url = "https://hacker-news.firebaseio.com/v0/topstories.json"
    
    try:
        req = urllib.request.Request(top_stories_url, headers={'User-Agent': 'Python-MVP-Bot'})
        with urllib.request.urlopen(req, timeout=10) as response:
            story_ids = json.loads(response.read().decode())[:15] # فحص أول 15 قصة للسرعة
    except Exception as e:
        return {"status": "error", "message": f"Failed to connect to HN API: {str(e)}"}
    
    analyzed_items = []
    
    for s_id in story_ids:
        item_url = f"https://hacker-news.firebaseio.com/v0/item/{s_id}.json"
        try:
            with urllib.request.urlopen(item_url, timeout=5) as resp:
                story = json.loads(resp.read().decode())
                if not story or 'title' not in story:
                    continue
                
                title = story.get('title', '').lower()
                matched_ai = [kw for kw in ai_keywords if kw in title]
                
                if matched_ai:
                    sentiment = "Neutral"
                    if any(pw in title for pw in positive_words):
                        sentiment = "Positive"
                    elif any(nw in title for nw in negative_words):
                        sentiment = "Negative"
                        
                    analyzed_items.append({
                        "id": s_id,
                        "title": story.get('title'),
                        "matched_model": matched_ai,
                        "sentiment": sentiment,
                        "url": story.get('url', 'No URL')
                    })
        except:
            continue
            
    return {
        "status": "success",
        "total_analyzed": len(analyzed_items),
        "insights": analyzed_items
    }

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        print("Running Self-Test for HN AI Sentiment MVP...")
        result = fetch_hn_ai_sentiment()
        print(json.dumps(result, indent=2, ensure_ascii=False))
        if result["status"] == "success":
            print("Self-Test Passed Successfully!")
            sys.exit(0)
        else:
            print("Self-Test Failed!")
            sys.exit(1)
    else:
        print("Use --self-test to execute the built-in test suite.")
