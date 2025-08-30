from flask import Flask, request, jsonify, session, flash, redirect, url_for,render_template
from config import Database
from flask_cors import CORS
import google.generativeai as genai


app = Flask(__name__)
CORS(app) 

app.secret_key = 'your_secret_key'
# Initialize Database
db = Database()

API_KEY='AIzaSyAbzNnyKxrjoJRBDakvvrAO0NIiKpLkZuo'
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")




#API Block

# Login API 
@app.route("/api/login", methods=["POST"])
def API_login():
    # Extract credentials from the request body
    data = request.get_json()  # Expecting JSON payload with 'username' and 'password'
    username = data.get("username")
    password = data.get("password")

    # Validate input
    if not username or not password:
        return jsonify({"success": False, "message": "Both username and password are required."}), 400

    # Query the database for the user
    selQry = f"SELECT * FROM tbl_login WHERE username = '{username}' and password='{password}'"
    user = db.fetchone(selQry)

    if user:
        # Save user info in session (optional for later use in the app)
        session['user_id'] = user['id']
        userId=user['id']

        # Check user type and respond accordingly
        if user['type'] == 'admin':
            return jsonify({"success": True, "message": "Login successful! Welcome, Admin.", "userId":'{userId}'}), 200
        else:
            return jsonify({"success": False, "message": "Login failed! Invalid Usertype."}), 401
    else:
        return jsonify({"success": False, "message": "Invalid username or password. Please try again."}), 401



@app.route("/api/prompt", methods=["POST"])
def prompt():
    try:
        # Get the JSON data from the request
        data = request.get_json()
        question = data.get("question")
        browserId=data.get("browserId")

        if not question:
            return jsonify({"success": False, "message": "Question not provided"}), 400

        # Generate SQL query based on question
        response_query = model.generate_content(
            f"we have a tbl_email that consists of `sender`, `subject`, `date`, `body` fields. "
            f"The date field has date and time. use like insted of = in the query. because if the query have a name or a subject then it shoud not the exact same in the data field , but it should have small spelling mistakes addons etc"
            f"you shoud examin the question and treat it with every possibilities, if the question refers to date or time you shoud use date(convert it to relevent format) like this: `date between '2023-01-01' and '2023-01-31'`"
            f"and anoter string datas should be processed with all 3 fields : sender, subject,body"
            f"eg: if the question is `Show me all the mails from reshma` then the query should be `SELECT sender,subject,date,body FROM tbl_email WHERE subject LIKE '%reshma%' or sender LIKE '%reshma%' or body LIKE '%reshma%' ORDER BY date DESC LIMIT 5` because the sender value should be reshma**@**.com"
            f"Your task is to Generate only the SELECT query (e.g., SELECT * FROM tble_mail WHERE condition) "
            f"from this question. Maximum 5 rows allowed. Question: {question}. "
            f"If no query can be generated, respond with 'no query found'."
        )
        print(response_query.text)

        if not response_query.text:
            return jsonify({"success": False, "message": "AI failed to generate query"}), 500
        
        if response_query.text.strip().lower() == "no query found":
            return jsonify({"success": False, "message": "We can't understand your question, please ask a relevant question"}), 200
        
        
        query_text = response_query.text.replace("`", "").replace("sql", "").strip().rstrip(";")
        #also add double quotes around the query
        # query_text = f'"{query_text}"'
        
        print(query_text)
        
       
        
        # Safely fetch data from the database
        try:
            datas = db.fetchall(query_text)
            print(datas)
          #  if datas contains You have an error in your SQL syntax return an error message
            if "You have an error in your SQL syntax" in datas:
                return jsonify({"success": False, "message": "You have an error in your SQL syntax"}), 400
            
            
        except Exception as db_error:
            return jsonify({"success": False, "message": f"Database error: {str(db_error)}"}), 500

        # Ensure data is available before passing to AI
        if not datas:
            return jsonify({"success": False, "message": "No matching data found"}), 200

        # Generate final response
        response = model.generate_content(
            f"We have some data in our database: {datas}. "
            f"This is our question: {question}. Provide an answer in a descriptive style. "
            f"If the question is unrelated to the data, respond with 'We can't provide results for this query, please ask a relevant question'."
        )

        if not response.text:
            return jsonify({"success": False, "message": "AI failed to generate a response"}), 500

        # Sanitize response before inserting into DB
        sanitized_response = response.text.replace("'", "").replace('"', '').strip()
        
        print("sanitized_response",sanitized_response)
        print("browserId",browserId)

        insQry = f"INSERT INTO `tbl_chat_history`(`query`, `response`,`browserId`) VALUES ('{question}', '{sanitized_response}','{browserId}')"
        db.single_insert(insQry)

        return jsonify({"success": True, "message": sanitized_response}), 200

    except Exception as e:
        print("Error:", e)
        return jsonify({"success": False, "message": "Internal Server Error"}), 500
    
@app.route("/api/prompt_per_date", methods=["GET"])
def prompt_per_date():
    try:
        # Query for counts grouped by date
        selQuery = """
            SELECT 
                COUNT(*) AS count, 
                DATE(date) AS date 
            FROM 
                tbl_chat_history 
            GROUP BY 
                DATE(date)
            ORDER BY 
                date;
        """
        data = db.fetchall(selQuery)

        # Query for count this year
        yearQuery = """
            SELECT 
                COUNT(*) AS year_count
            FROM 
                tbl_chat_history
            WHERE 
                YEAR(date) = YEAR(CURRENT_DATE());
        """
        yearData = db.fetchone(yearQuery)

        # Query for count this month
        monthQuery = """
            SELECT 
                COUNT(*) AS month_count
            FROM 
                tbl_chat_history
            WHERE 
                YEAR(date) = YEAR(CURRENT_DATE()) 
                AND MONTH(date) = MONTH(CURRENT_DATE());
        """
        monthData = db.fetchone(monthQuery)

        # Query for count today
        dayQuery = """
            SELECT 
                COUNT(*) AS day_count
            FROM 
                tbl_chat_history
            WHERE 
                DATE(date) = CURRENT_DATE();
        """
        dayData = db.fetchone(dayQuery)

        # Build the response structure
        response = {
            "success": True,
            "count_by_date": data,
            "overall_count": {
                "year": yearData["year_count"] if yearData else 0,
                "month": monthData["month_count"] if monthData else 0,
                "day": dayData["day_count"] if dayData else 0,
            },
            "message": "Fetching data successful",
        }
        print(response)

        return response

    except Exception as e:
        return {"success": False, "message": str(e)}
    
#route for email_per_date
@app.route("/api/email_per_date", methods=["GET"])
def email_per_date():
    try:
        # Query for counts grouped by date
        selQuery = """
            SELECT 
                COUNT(*) AS count, 
                DATE(date) AS date 
            FROM 
                tbl_email 
            GROUP BY 
                DATE(date)
            ORDER BY 
                date;
        """
        data = db.fetchall(selQuery)

        # Query for count this year
        yearQuery = """ 
            SELECT 
                COUNT(*) AS year_count
            FROM 
                tbl_email
            WHERE 
                YEAR(date) = YEAR(CURRENT_DATE());
        """
        yearData = db.fetchone(yearQuery)

        # Query for count this month
        monthQuery = """
            SELECT 
                COUNT(*) AS month_count
            FROM 
                tbl_email
            WHERE 
                YEAR(date) = YEAR(CURRENT_DATE()) 
                AND MONTH(date) = MONTH(CURRENT_DATE());
        """
        monthData = db.fetchone(monthQuery)

        # Query for count today
        dayQuery = """
            SELECT 
                COUNT(*) AS day_count
            FROM 
                tbl_email
            WHERE 
                DATE(date) = CURRENT_DATE();
        """
        dayData = db.fetchone(dayQuery)

        # Build the response structure
        response = {
            "success": True,
            "count_by_date": data,
            "overall_count": {
                "year": yearData["year_count"] if yearData else 0,
                "month": monthData["month_count"] if monthData else 0,
                "day": dayData["day_count"] if dayData else 0,
            },
            "message": "Fetching data successful",
        }
        print(response)

        return response

    except Exception as e:
        return {
            "success": False,
            "message": str(e),
            }
        
  
    
# password="vhhs tdvn coti oeyo"
from imap_tools import MailBox, AND, MailboxLoginError
import mysql.connector

email_user = "samsonsabu12d@gmail.com"
email_pass = "moil zikx gvid cayn"  
host = "imap.gmail.com"

@app.route("/api/sync_email", methods=["GET"])
def sync_email():
    try:
       
        
        # Get the last synced UID from the database
        last_uid_query = "SELECT COALESCE(MAX(uid), 0) as last_uid FROM `tbl_email`"
        last_uid_result = db.fetchone(last_uid_query)
        print(last_uid_result)
        last_uid = last_uid_result['last_uid']
        print("last_uid",last_uid)

        with MailBox(host).login(email_user, email_pass) as mailbox:
            # Fetch all emails after last UID, regardless of attachments
            for msg in mailbox.fetch(f'UID {last_uid + 1}:*'):
                print(msg.from_, msg.date, msg.subject, len(msg.text or ''))
                uid = msg.uid
                
                # Check if UID already exists
                selQry = f"SELECT * FROM `tbl_email` WHERE `uid`={uid}"
                data = db.fetchall(selQry)
                if len(data) > 0:
                    print("already exist")
                    continue
                else:
                    sender = msg.from_
                    subject = msg.subject
                    date = msg.date
                    # Only use plain text body, ignore attachments and HTML
                    body = msg.text if msg.text else ''  # Use empty string if no text content
                    
                    # Escape special characters for MySQL
                    subject = mysql.connector.conversion.MySQLConverter().escape(subject)
                    body = mysql.connector.conversion.MySQLConverter().escape(body)
                    
                    # Insert only text data, no attachment information
                    insQry = f"INSERT INTO `tbl_email`(`sender`, `subject`, `date`, `body`, `uid`) VALUES ('{sender}', '{subject}', '{date}', '{body}', {uid})"
                    db.single_insert(insQry)
                    
        return {"success": True, "message": "Fetching data successful"}
    except Exception as e:
        return {"success": False, "message": str(e)}
    
    
@app.route("/api/check_deleted_emails", methods=["GET"])
def check_deleted_emails():
    try:
        print("Starting deleted emails check")
        
        # Get all email UIDs from database
        selQry = "SELECT uid FROM tbl_email WHERE delete_status = 0"
        db_emails = db.fetchall(selQry)
        db_uids = set(int(email['uid']) for email in db_emails if email['uid'] is not None)
        print(f"Database UIDs retrieved: {len(db_uids)} UIDs found")
        
        if not db_uids:
            print("No emails to check in database")
            return {"success": True, "message": "No emails to check"}
        
        # Connect to IMAP server with timeout
        print("Connecting to IMAP server")
        try:
            with MailBox(host, timeout=60).login(email_user, email_pass) as mailbox:
                # Fetch all UIDs from server by looping through all messages
                server_uids = set()
                print("Fetching all server UIDs")
                for msg in mailbox.fetch(criteria='ALL', bulk=True):
                    server_uids.add(int(msg.uid))
                print(f"Server UIDs retrieved: {len(server_uids)} UIDs found")
                
                # Find deleted emails (UIDs in DB but not on server)
                deleted_uids = db_uids - server_uids
                print(f"Deleted UIDs identified: {len(deleted_uids)} emails")
                
                if deleted_uids:
                    # Batch update to handle large sets safely
                    batch_size = 100
                    deleted_list = list(deleted_uids)
                    for i in range(0, len(deleted_list), batch_size):
                        batch = deleted_list[i:i + batch_size]
                        updateQry = f"""
                            UPDATE tbl_email 
                            SET delete_status = 1 
                            WHERE uid IN ({','.join(map(str, batch))})
                        """
                        db.execute(updateQry)
                    print(f"Updated {len(deleted_uids)} emails with delete_status = 1")
                    
                    return {
                        "success": True,
                        "message": f"Updated {len(deleted_uids)} deleted emails",
                        "deleted_count": len(deleted_uids),
                        "deleted_uids": list(deleted_uids)
                    }
                else:
                    print("No emails were deleted")
                    return {
                        "success": True,
                        "message": "No emails were deleted"
                    }
        except MailboxLoginError as login_err:
            print(f"IMAP login failed: {str(login_err)}")
            return {
                "success": False,
                "message": "Failed to login to IMAP server. Check credentials."
            }
                
    except Exception as e:
        print(f"Error checking deleted emails: {str(e)}", exc_info=True)
        return {
            "success": False,
            "message": f"Error checking deleted emails: {str(e)}"
        }
    

@app.route("/api/get_deleted_emails", methods=["GET"])
def get_deleted_emails():
    try:
        # Optional parameter for pagination
        page = request.args.get("page", default=1, type=int)
        per_page = request.args.get("per_page", default=10, type=int)
        
        # Calculate offset for pagination
        offset = (page - 1) * per_page
        
        # Query to get deleted emails with pagination
        selQry = f"""
            SELECT * 
            FROM tbl_email 
            WHERE delete_status = 1 
            ORDER BY date DESC 
            LIMIT {per_page} OFFSET {offset}
        """
        deleted_emails = db.fetchall(selQry)
        
        # Get total count of deleted emails for pagination info
        countQry = "SELECT COUNT(*) as total FROM tbl_email WHERE delete_status = 1"
        total_result = db.fetchone(countQry)
        total_deleted = total_result['total'] if total_result else 0
        
        # Calculate total pages
        total_pages = (total_deleted + per_page - 1) // per_page
        
        response = {
            "success": True,
            "data": deleted_emails,
            "pagination": {
                "current_page": page,
                "per_page": per_page,
                "total_items": total_deleted,
                "total_pages": total_pages
            },
            "message": "Deleted emails retrieved successfully"
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error retrieving deleted emails: {str(e)}"
        }), 500

    
#get all mails
@app.route("/api/get_all_email", methods=["GET"])
def get_all_email():
    try:
        selQry=f"SELECT * FROM `tbl_email` order by id desc"
        emails=db.fetchall(selQry)
        return {"success": True, "message": emails}
    except Exception as e:
        return {"success": False, "message": str(e)}
    

@app.route("/api/get_chat_history_chart_data", methods=["GET"])
def get_chat_history_chart_data():
    try:
        query_data = db.fetchall("SELECT `query`, COUNT(`query`) as query_count FROM `tbl_chat_history` GROUP BY `query`")
        response_data = db.fetchall("SELECT `response`, COUNT(`response`) as response_count FROM `tbl_chat_history` GROUP BY `response`")

        return jsonify({
            "success": True,
            "query": query_data,
            "response": response_data
        })

    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

@app.route("/api/get_email_chart_data", methods=["GET"])
def get_email_chart_data():
    try:
        query = """
        select sender,count(sender) as sender_count from tbl_email group by sender
        """
        data = db.fetchall(query)

        return jsonify({"success": True, "data": data})

    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

       

#api for getting the chat history
@app.route("/api/get_chat_history", methods=["POST"])
def get_chat_history():
    try:
        #get browserId from request
        data = request.get_json()
        browserId=data.get("browserId")
        selQry=f"SELECT * FROM `tbl_chat_history` WHERE `browserId`='{browserId}' order by id desc"
        chat_history=db.fetchall(selQry)
        return {"success": True, "message": chat_history}
    except Exception as e:
        return {"success": False, "message": str(e)}
    


    

    
#all chat history
@app.route("/api/get_all_chat_history", methods=["GET"])
def get_all_chat_history():
    try:
        selQry=f"SELECT * FROM `tbl_chat_history` order by id desc"
        chat_history=db.fetchall(selQry)
        return {"success": True, "message": chat_history}
    except Exception as e:
        return {"success": False, "message": str(e)}
    

    

# Modify /api/block_user to include date
@app.route("/api/block_user", methods=["POST"])
def block_user():
    data = request.get_json()
    browserId = data.get("browserId")
    selQry = f"SELECT * FROM `tbl_blocklist` WHERE `browserId`='{browserId}'"
    data = db.fetchall(selQry)
    if len(data) > 0:
        return {"success": False, "message": "User already blocked"}
    else:
        insQry = f"INSERT INTO `tbl_blocklist`(`browserId`, `date`) VALUES ('{browserId}', NOW())"
        db.single_insert(insQry)
        return {"success": True, "message": "User blocked successfully"}
    
#api for getting the blocked user with browser id
@app.route("/api/get_blocked_user", methods=["GET"])
def get_blocked_user():
    try:
        selQry=f"SELECT * FROM `tbl_blocklist`"
        chat_history=db.fetchall(selQry)
        return {"success": True, "message": chat_history}
    except Exception as e:
        return {"success": False, "message": str(e)}

#unblock user
@app.route("/api/unblock_user", methods=["POST"])
def unblock_user():
    try:
        #get browserId from request
        data = request.get_json()
        browserId=data.get("browserId")
        selQry=f"SELECT * FROM `tbl_blocklist` WHERE `browserId`='{browserId}'"
        data=db.fetchall(selQry)
        if len(data)>0:
            delQry=f"DELETE FROM `tbl_blocklist` WHERE `browserId`='{browserId}'"
            db.execute(delQry)            
            return {"success": True, "message": "User unblocked successfully"}
        else:
            return {"success": False, "message": "User not blocked"}
    except Exception as e:
        return {"success": False, "message": str(e)}
    

@app.route("/api/get_user_activity", methods=["GET"])
def get_user_activity():
    try:
        # Get the browserId from query parameters
        browserId = request.args.get("browserId")
        
        print(browserId)
        
        if not browserId:
            return jsonify({"success": False, "message": "browserId is required"}), 400
        
        # Use parameterized query to prevent SQL injection
        selQry = f"SELECT * FROM `tbl_chat_history` WHERE `browserId` = '{browserId}' ORDER BY `id` DESC"
        chat_history = db.fetchall(selQry)
        
        # Return the chat history
        return jsonify({"success": True, "data": chat_history})
    
    except Exception as e:
        return jsonify({"success": False, "message": "An error occurred while fetching user activity"}), 500

@app.route("/api/chat_length_stats", methods=["GET"])
def chat_length_stats():
    selQry = "SELECT AVG(LENGTH(query)) as avg_query_len, AVG(LENGTH(response)) as avg_response_len FROM tbl_chat_history"
    data = db.fetchone(selQry)
    return {"success": True, "data": data}

@app.route("/api/blocked_per_date", methods=["GET"])
def blocked_per_date():
    selQry = "SELECT DATE(date) as date, COUNT(*) as count FROM tbl_blocklist GROUP BY DATE(date)"
    data = db.fetchall(selQry)
    return {"success": True, "data": data}

# running application 
if __name__ == '__main__': 
    app.run(host='0.0.0.0', port=5000, debug=True) 