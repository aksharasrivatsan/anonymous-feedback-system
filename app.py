from flask import Flask, request, jsonify    # importing Flask: to build a web server | request: to access data sent from clent | jsonify: python data converted to JSON to send back to the client
from pymongo import MongoClient              # to connect python to mongodb
from datetime import datetime                # for documenting the time when feedback was submitted
from dotenv import load_dotenv               # load environment variables seamlessly (instead of hardcoding mongodb connection)
from textblob import TextBlob                # Library used to analyze the feedback's 'sentiment'

load_dotenv()                                # Load environment variables from .env file

app = Flask(__name__)

mongo_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
client = MongoClient(mongo_uri)              # To connect to mongodb (database)
db = client.feedback_db                      # name of the database "feedback_db"
collection = db.feedbacks                    # collection containing tables


# submitting feedback
@app.route('/feedback',method=['POST'])      # defines the URL /feedback (where people submit feedback)
def submit_feedback():
    data = request.json                      # gets the data from the user in JSON format
    rating = data.get('rating')  
    comment = data.get('comment')
    timestamp = datetime.utcnow()            # returns the current date and time in Coordinated Universal Time (UTC)

    #validating the entries
    if not(isinstance(rating, int) and 1<=rating<=5):
        return jsonify({'error':'Rating should be an integer between 1 to 5'}), 400
    
        # The above is in the form of a python dictionary and is converted to JSON response.
        # It tells the Flask to return this as the response body. 400 is the HTTP status code to indicate an error.
    
    blob = TextBlob(comment or "")            # Sentiment analysis using TextBlob
    polarity = blob.sentiment.polarity
    if polarity > 0.1:
        sentiment = "positive"
    elif polarity < -0.1:
        sentiment = "negative"
    else:
        sentiment = "neutral"
      
    feedback = {'rating': rating, 'comment': comment, 'timestamp': timestamp}  #else, the rating, comment and timestamp is converted to a dictionary and is saved to the database
    collection.insert_one(feedback)
    return jsonify({'message': 'Feedback submitted successfully!', 'sentiment': sentiment}), 201  # returns a confirmation message that the entries has been saved


# retrieveing feedback
@app.route('/feedback',method=['GET'])       # defines the URL /feedback (where people retrieve feedback)
def get_feedback():
    keyword = request.args.get('keyword')
    query = {}
    if keyword:
        query['comment'] = {'$regex': keyword, '$options': 'i'}  # Case-insensitive search for keyword in comment
      
    # feedbacks = list(collection.find({})) this will also return the internal _id field of mongodb  
    feedbacks = list(collection.find(query, {'_id': 0}))
    return jsonify(feedbacks)  


if __name__ == '__main__':                   # __name__ being a special in-built variable in Python, it changes itself to "__main__" when ran.
    app.run(debug=True)                      # file name is 'app.py'
