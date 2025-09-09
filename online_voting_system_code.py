import mysql.connector
import hashlib

# Database connection
db = mysql.connector.connect(
    host="localhost",
    user="root",  # Replace with your MySQL username
    password="xyz",  # Replace with your MySQL password
    database="voting_db"
)
cursor = db.cursor()

# Function to hash passwords
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Function for voter registration
def register_voter():
    username = input("Enter a unique username: ")
    password = input("Enter a password: ")
    hashed_password = hash_password(password)
    
    query = "INSERT INTO voters (username, password) VALUES (%s, %s)"
    values = (username, hashed_password)
    
    try:
        cursor.execute(query, values)
        db.commit()
        print("Registration successful.")
    except mysql.connector.IntegrityError:
        print("Username already exists. Please choose a different username.")

# Function for voter login
def login_voter():
    username = input("Enter username: ")
    password = input("Enter password: ")
    hashed_password = hash_password(password)
    
    query = "SELECT id, has_voted FROM voters WHERE username = %s AND password = %s"
    cursor.execute(query, (username, hashed_password))
    result = cursor.fetchone()
    
    if result:
        voter_id, has_voted = result
        if has_voted:
            print("You have already voted.")
            return None
        else:
            print("Login successful.")
            return voter_id
    else:
        print("Invalid username or password.")
        return None

# Function to display candidates
def display_candidates():
    query = "SELECT id, name FROM candidates"
    cursor.execute(query)
    candidates = cursor.fetchall()
    
    print("\nAvailable Candidates:")
    for candidate in candidates:
        print(f"{candidate[0]}. {candidate[1]}")

# Function to cast a vote
def cast_vote(voter_id):
    display_candidates()
    candidate_id = int(input("Enter the candidate ID you wish to vote for: "))
    
    # Record the vote in the votes table
    query = "INSERT INTO votes (voter_id, candidate_id) VALUES (%s, %s)"
    cursor.execute(query, (voter_id, candidate_id))
    
    # Update the candidate's vote count
    query = "UPDATE candidates SET votes = votes + 1 WHERE id = %s"
    cursor.execute(query, (candidate_id,))
    
    # Mark voter as having voted
    query = "UPDATE voters SET has_voted = TRUE WHERE id = %s"
    cursor.execute(query, (voter_id,))
    
    db.commit()
    print("Vote cast successfully!")

# Function to view the voting results
def view_results():
    query = "SELECT name, votes FROM candidates ORDER BY votes DESC"
    cursor.execute(query)
    results = cursor.fetchall()
    
    print("\nVoting Results:")
    for candidate in results:
        print(f"{candidate[0]}: {candidate[1]} votes")

# Main menu for the Online Voting System
def main_menu():
    while True:
        print("\n--- Online Voting System ---")
        print("1. Register as a Voter")
        print("2. Login and Vote")
        print("3. View Results")
        print("4. Exit")
        
        choice = input("Choose an option: ")
        
        if choice == '1':
            register_voter()
        elif choice == '2':
            voter_id = login_voter()
            if voter_id:
                cast_vote(voter_id)
        elif choice == '3':
            view_results()
        elif choice == '4':
            print("Exiting the system.")
            break
        else:
            print("Invalid choice. Please try again.")

# Run the main menu
main_menu()

# Close the database connection
cursor.close()
db.close()

